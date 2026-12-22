import asyncio, io, re, shutil, struct, sys, time, uuid, zlib
from pathlib import Path

home = Path.home()
folder = Path.cwd() / sys.argv[1]
kind = sys.argv[1]
port = 42172
log = folder / "server.out"
players = ["Trader", "Thief"]


def varint(number):
    output = bytearray()
    while number >= 128:
        output.append(number & 127 | 128)
        number >>= 7
    output.append(number)
    return bytes(output)


def string(value):
    data = value.encode()
    return varint(len(data)) + data


def read_int(stream):
    result = 0
    for offset in range(0, 35, 7):
        value = stream.read(1)[0]
        result |= (value & 127) << offset
        if value < 128:
            return result
    raise ValueError("invalid packet")


async def play(name):
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    compressed = False
    loaded = False

    def send(packet, data=b""):
        payload = varint(packet) + data
        if compressed:
            payload = b"\0" + payload
        writer.write(varint(len(payload)) + payload)

    send(0, varint(779) + string("localhost") + struct.pack(">H", port) + b"\x02")
    send(0, string(name) + uuid.uuid4().bytes)
    phase = "login"
    while True:
        size = 0
        for offset in range(0, 28, 7):
            digit = (await reader.readexactly(1))[0]
            size |= (digit & 127) << offset
            if digit < 128:
                break
        stream = io.BytesIO(await reader.readexactly(size))
        if compressed and read_int(stream):
            stream = io.BytesIO(zlib.decompress(stream.read()))
        packet = read_int(stream)
        if phase == "login":
            if packet == 2:
                send(3)
                compressed = True
                phase = "configuration"
                send(0, string("en_us") + bytes([16, 0, 1, 127, 1, 0, 1, 0]))
            elif packet == 6:
                send(5)
            elif packet != 3:
                raise RuntimeError((phase, packet, stream.read(200)))
        elif phase == "configuration":
            if packet == 15:
                send(7, b"\x00")
            elif packet == 3:
                send(3)
                phase = "play"
            elif packet == 4:
                send(4, stream.read())
            elif packet == 5:
                send(5, stream.read())
            elif packet == 2:
                raise RuntimeError(stream.read(200))
        elif packet == 74:
            teleport = read_int(stream)
            pos = stream.read(24)
            print(name, "teleport", struct.unpack(">ddd", pos))
            send(0, varint(teleport) + pos + bytes(8))
            if not loaded:
                send(44)
                loaded = True
        elif packet == 12:
            send(11, struct.pack(">f", 25.0))
        elif packet == 46:
            send(28, stream.read())
        elif packet == 63:
            send(45, stream.read())
        elif packet == 33:
            raise RuntimeError(stream.read(200))
        await writer.drain()


def prepare():
    folder.mkdir()
    stock = home / 'stock1072'
    base = stock / 'snapshot'
    shutil.copytree(base/'world', folder/'world')
    for name in ['server.properties','eula.txt','whitelist.json','ops.json']:
        shutil.copy2(base/name,folder)
    props = (folder/'server.properties').read_text().splitlines()
    for setting in ['server-ip=127.0.0.1','server-port=42172','enable-query=false','enable-rcon=false','management-server-enabled=false']:
        assert setting in props
    if kind in ['nightly','profile']:
        shutil.copy2(stock/'nightly/calcite.properties',folder)
        return ['../bin/calcite/calcite']
    shutil.copy2('start.sh',folder)
    if kind == 'vanilla':
        shutil.copy2('vanilla.jar',folder)
    else:
        (folder/'.fabric/server').mkdir(parents=True)
        shutil.copy2('vanilla.jar',folder/'.fabric/server/26.4.1-server.jar')
        shutil.copy2('fabric.jar',folder/'vanilla.jar')
        if kind=='spark':
            (folder/'config/spark').mkdir(parents=True)
            (folder/'config/spark/config.json').write_text('{"backgroundProfiler":false}')
            (folder/'mods').mkdir()
            for pattern in ['fabric-api-*','spark-*']:
                mod, = (home/'six-1422/fabric-perf/mods').glob(pattern+'.jar')
                shutil.copy2(mod,folder/'mods')
        if kind=='perf':
            (folder/'mods').mkdir()
            for pattern in ['fabric-api-*','lithium-*','krypton-*','ferritecore-*']:
                mod, = (home/'six-1422/fabric-perf/mods').glob(pattern+'.jar')
                shutil.copy2(mod,folder/'mods')
    return ['bash','start.sh']


async def main():
    cmd = prepare()
    with log.open("wb") as output:
        server = await asyncio.create_subprocess_exec(*cmd, cwd=folder, stdin=asyncio.subprocess.PIPE, stdout=output, stderr=output)
    bots = []

    def check():
        if server.returncode is not None:
            raise RuntimeError(log.read_text()[-1000:])
        for bot in bots:
            if bot.done():
                bot.result()

    def send(command):
        print(time.strftime("%T"), command)
        server.stdin.write((command + "\n").encode())

    async def expect(phrase):
        for attempt in range(1200):
            check()
            if phrase in log.read_text():
                return
            await asyncio.sleep(0.2)
        raise RuntimeError(log.read_text()[-1000:])

    async def window():
        check()
        send('list')
        if kind == 'profile':
            send('profile start 10m --local')
            send('health')
        if kind=='spark':
            send('spark profiler start')
            await expect('Profiler is now running')
        start = log.stat().st_size
        begin = time.monotonic()
        for step in range(1,121):
            await asyncio.sleep(begin + step*5 - time.monotonic())
            check()
            send('tick query')
            if kind=='profile' and step%12==0:
                send('health')
                send('execute if entity @e[type=!player]')
        elapsed=time.monotonic()-begin
        if kind=='spark':
            send('spark profiler stop --save-to-file')
            await expect('Profiler stopped & save complete')
            capture, = (folder/'config/spark').glob('*.sparkprofile')
            assert capture.stat().st_size > 0
        send('list')
        await asyncio.sleep(3)
        check()
        lines=log.read_bytes()[start:].decode(errors='replace')
        means=[float(value) for value in re.findall(r'Average time per tick: ([\d.]+)',lines)]
        assert len(means)==120 and '2 of a max' in lines and not re.search(r'(Trader|Thief) (left the game|lost connection)', lines), (len(means), lines[-500:])
        if kind=='profile':
            if 'Profile complete' not in lines: send('profile stop --local')
            await asyncio.sleep(5)
            assert list(folder.glob('debug/profiling/*.calcite-profile.json'))
        print('RESULT',kind,elapsed,sum(means)/len(means))
        (folder/'samples').write_text(' '.join(map(str,means)))

    try:
        await expect("Done (")
        send("seed")
        for name in players:
            bots.append(asyncio.create_task(play(name)))
            await expect(name + " joined the game")
            send(f"gamemode survival {name}")
            for effect in ["resistance", "regeneration", "saturation"]:
                send(f"effect give {name} minecraft:{effect} 999999 255 true")
        send("difficulty hard")
        send("tp Trader 0.5 150 0.5")
        send("tp Thief 192.5 150 0.5")
        await asyncio.sleep(45)
        check()
        await window()
    finally:
        if server.returncode is None:
            send("stop")
            assert await asyncio.wait_for(server.wait(), 90) == 0
        for bot in bots:
            bot.cancel()
        await asyncio.gather(*bots, return_exceptions=True)


asyncio.run(main())

