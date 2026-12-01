# Temporary pg_featureserv placeholder

This health-only image replaces the retired feature server while its ECS
infrastructure awaits removal. It contains a static Go binary, no shell or
package manager, and no database client or third-party Go dependencies.
It ignores the old database environment variables and never connects to Postgres.

The existing ECS entrypoint `/entrypoint.sh` and command `./pg_featureserv`
remain compatible. `/entrypoint.sh` is an executable link to `/pg_featureserv`,
not a shell script. The server runs as UID/GID 65534, binds to `0.0.0.0`, and
uses `PGFS_SERVER_HTTPPORT` (default `8080`).

GET/HEAD `/`, `/health`, `/healthz`, and `/features/` return 200. The existing
ALB target group checks `/features/` on port 8080 and requires a direct 200
response, including the trailing slash. This endpoint returns only `ok`, with
no feature data. All other paths, including the retired feature endpoints,
return 410. This does not restore the Cumulus
API's `/features` proxy or change its health checks. HTTPS is not served here.

Build and run locally with the same overrides as ECS:

```sh
docker build --platform linux/amd64 -t cumulus-pg_featureserv:placeholder pg_featureserv
docker run --rm -p 8080:8080 --entrypoint /entrypoint.sh cumulus-pg_featureserv:placeholder ./pg_featureserv
```

The image includes a health check using `/pg_featureserv --healthcheck`.
If ECS specifies its own container health check, it must use an executable
available in this image, for example `["CMD", "/pg_featureserv", "--healthcheck"]`;
shell, curl, and wget commands are unavailable. Check any direct load-balancer
health check against one of the supported health paths before rollout.

The restored `cwbi-{dev,test,prod}-build-push-pg_featureserv.yml` workflows build
for `linux/amd64`, run tests during the build, and push to the existing
`cumulus-pg_featureserv` ECR repository with `latest` and the environment tag.
They retain the previous branch/path triggers and manual dispatch. The existing
external deployment automation is responsible for replacing running ECS tasks
after the push; these workflows do not invoke ECS deployment themselves.

Remove this directory and its three workflows once infrastructure removal is
complete. Do not restore the upstream pg_featureserv image or API proxy.
