FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mtl/ mtl/

# MapLibre GL JS from the npm tarball, hash-verified; build fails on mismatch.
ARG MAPLIBRE_VERSION=5.24.1
ARG MAPLIBRE_SHA256=b84d7fdf7fba5922fd3fff9a92733936c7a03b99165afc6c84f41c311bdbfa9d
RUN python - <<'PY'
import hashlib, io, os, tarfile, urllib.request
v, want = os.environ["MAPLIBRE_VERSION"], os.environ["MAPLIBRE_SHA256"]
url = f"https://registry.npmjs.org/maplibre-gl/-/maplibre-gl-{v}.tgz"
data = urllib.request.urlopen(url, timeout=60).read()
got = hashlib.sha256(data).hexdigest()
if got != want:
    raise SystemExit(f"maplibre sha256 mismatch: {got} != {want}")
with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as t:
    for name in ("maplibre-gl.js", "maplibre-gl.css"):
        f = t.extractfile(f"package/dist/{name}")
        with open(f"/app/mtl/static/{name}", "wb") as out:
            out.write(f.read())
        os.chmod(f"/app/mtl/static/{name}", 0o644)
PY

USER 10001
EXPOSE 8080
CMD ["python", "-m", "mtl"]
