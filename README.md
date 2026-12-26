# thirteen.enterprises

[Thirteen Enterprises](https://thirteen.enterprises/) is a directory of independent projects by select individuals.

## Author

Aleksey Chaban

## Status

Maintenance.

## Repository layout

- `index.html`: directory and page metadata.
- `css/`: site stylesheet.
- `img/`: existing brand and social-preview assets.
- `CNAME`, `robots.txt`, `sitemap.xml`: existing hosting and discovery files.

## Preview locally

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/. No dependency installation is required. The source preview omits analytics. To build a local preview without analytics, run `python3 scripts/build.py` and serve `dist/` instead.

## Verify

Run `python3 -m unittest discover -s tests -v`. CI uses a synthetic analytics identifier; no production value is needed in pull requests.

## GitHub Pages publishing

Configure the repository Actions variable `CLOUDFLARE_WEB_ANALYTICS_TOKEN` with the existing Cloudflare Web Analytics site token in Settings → Secrets and variables → Actions → Variables. The token is not tracked in source; the production builder injects the value only into the published HTML. It is a public browser-side identifier, not an authentication secret. The Pages deployment artifact necessarily includes that same public HTML.

Before approving a merge of the migration, set Settings → Pages → Build and deployment → Source to **GitHub Actions**, and retain the existing custom domain and DNS. The workflow deploys only from main, fails if configuration is missing or invalid, and uploads only `dist/`. After the approved merge, verify the deployment and homepage, links, metadata and the existing custom domain. No change to DNS is required.

## License

Implementation code: [Apache License 2.0](LICENSE). Original authored content is all rights reserved to the extent of rights held; third-party material retains its own terms. See [license scope](LICENSE-SCOPE.md) and [attribution notices](NOTICE) for the exact distinction.
