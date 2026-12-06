FROM rust:1.95-slim AS build

WORKDIR /src
COPY Cargo.toml ./
RUN mkdir src && echo "fn main() {}" > src/main.rs && cargo build --release
RUN rm -rf src
COPY . .
RUN cargo build --release

FROM gcr.io/distroless/cc-debian12:nonroot

WORKDIR /app
COPY --from=build /src/target/release/{{project_slug}} ./server
ENV PORT=8080
EXPOSE 8080
USER nonroot:nonroot
HEALTHCHECK --interval=10s --timeout=3s --retries=3 CMD ["/app/server", "--healthcheck"]
ENTRYPOINT ["/app/server"]
