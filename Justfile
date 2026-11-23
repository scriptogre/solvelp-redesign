# Render every page into dist/
build:
    mkdir -p dist
    cp -r static dist/
    for page in dashboard billing usage signin; do uvx --from jinja2-cli jinja2 templates/$page.html data.json > dist/$page.html || exit 1; done
    open dist/dashboard.html
