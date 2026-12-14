# Calcite store prototype

From the repository root, run these in separate terminals:

```sh
calx serve prototypes/store --bind 127.0.0.1 --port 8460
calx run src/directory/marketplace.calx
```

Open [Store](http://127.0.0.1:8460/), [Studio](http://127.0.0.1:8460/#/studio) or
[screenshots](http://127.0.0.1:8460/review/). Use `127.0.0.1`, not `localhost`.
The publishing service accepts browser requests from `http://127.0.0.1:8460`.
Serve only `prototypes/store`, never the repository or the service's data directory.

The public catalogue and analytics use sample data. Studio keeps profile edits,
media and drafts in the browser. **Upload bundle** opens the local publishing
service. Importing a draft copies its listing text and tags, not its media.
Review decisions do not publish to the public directory, sign a build or install it.

## Publishing

The service creates `build/marketplace` under its working directory. The SQLite
database, bundles and keys there are private. Select `creator.key` in
[Publishing & MCP](http://127.0.0.1:8460/#/studio/automation) and `admin.key` in
[Reviews](http://127.0.0.1:8460/#/studio/admin). The browser holds the selected
credentials in memory until disconnect or reload. To try a second publisher,
start the service with `calx run src/directory/marketplace.calx -- pinewood`
and use `creator-pinewood.key`.

1. Create a project with its `plugin.toml` ID, type, name and summary. A Mod Port
   also needs an HTTPS link to the original mod, its authors and permission basis.
   No repository or Git tag is required.
2. Upload a built `.calcite` archive (16 MiB maximum, 64 MiB expanded). Its
   manifest supplies the ID and version. The service does not run the build.
3. Review the submission and bundle details as an admin. Return to the creator
   view and refresh to see the decision and feedback. Identical bytes return
   the existing submission. A different digest requires its own review, even
   if the version hasn't changed.

## MCP

For local files, build the stdio transport from the repository root:

```sh
calx build src/directory/agent.calx -o build/market-agent
```

Configure the MCP client to launch that binary with two arguments: the absolute
path to the **creator** key file and the absolute path to a dedicated bundle
output directory. Keep the service running. `upload_file` takes the filename
within that directory, not a path. Do not give the agent an admin key.

For HTTP clients use `http://127.0.0.1:8461/mcp` with bearer authentication
from the creator key. The service accepts MCP JSON-RPC POST requests.
Both transports support `tools/list`, the following tools and the resources
`calcite://studio/projects` and `calcite://studio/releases`.

| Action | Tools | Arguments |
| --- | --- | --- |
| Find a listing | `list_projects`, `get_project` | `get_project` takes `project` |
| Create | `create_project` | `project`, `kind` (`plugin` or `port`), `name`, `summary`; ports add `upstream`, `authors`, `license` |
| Edit | `update_project` | `project`, `revision` and changed fields; `repository: null` removes a source link |
| Submit | `upload_file` (stdio only), `upload_release` | `project`, `revision`, `file` or base64 `bundle`, optional `notes` |
| Read reviews | `list_releases`, `get_release` | Optional `project` for the list; `sha256` for one submission |
| Follow activity | `list_events` | Optional `project` and exclusive `after` event ID, up to 100 events per call |

Use the latest listing revision for edits and uploads. On a conflict, read the
listing again and reconcile changes before resubmitting.

## Admin automation

Under [Webhooks](http://127.0.0.1:8460/#/studio/admin/webhooks), register an
HTTPS destination and choose events: `project.created`, `project.updated`,
`release.created`, `release.updated`, `review.requested`, `review.approved` or
`review.rejected`. Subscriptions apply to new events across publishers.

Each POST contains `id`, `type`, `creator`, `project`, `created` (UTC) and `data`.
Review events include `data.version` and `data.sha256`. Verify
`X-Calcite-Signature` against `sha256=` plus the lowercase hex HMAC-SHA256 of
`X-Calcite-Timestamp`, a literal period and the **raw body**. Use the text of
`webhook.key` as the HMAC key, not the decoded hex. Check timestamp freshness
and deduplicate by `X-Calcite-Event-Id`. Return a 2xx response within five
seconds. Failed deliveries retry after 10 seconds, 1 minute, 5 minutes and
30 minutes. The admin can retry exhausted deliveries manually.

An admin process on this machine can POST JSON to `http://127.0.0.1:8461/admin`
with the admin bearer credential. Use `{"name":"overview","arguments":{}}`
to read the queue. To record a decision, send `name: "decide"` with
`arguments` containing `project`, `version`, `sha256`, `state` (`approved` or
`rejected`) and optional `feedback`. A webhook acknowledgment is not an approval.

`calx test src/directory/marketplace.calx` exercises ownership, revisions,
review identity and signed webhook retries using an in-memory database and a
loopback receiver.
