ARG GO_VERSION=1.26.10
FROM golang:${GO_VERSION}-alpine AS builder
WORKDIR /src
COPY go.mod main.go main_test.go ./
RUN go test ./... && go vet ./...
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/pg_featureserv . \
    && ln -s /pg_featureserv /out/entrypoint.sh

FROM scratch
WORKDIR /
# Executable compatibility link, not a shell script: supports existing ECS overrides.
COPY --from=builder /out/ /
USER 65534:65534
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD ["/pg_featureserv", "--healthcheck"]
ENTRYPOINT ["/entrypoint.sh"]
CMD ["./pg_featureserv"]
