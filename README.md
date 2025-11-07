git remote set-url origin https://github.com/jkritsch4/SideArm-Sports-MaxPreps-Data.git# GitHub Codespaces ♥️ React

Welcome to your shiny new Codespace running React! We've got everything fired up and running for you to explore React.

You've got a blank canvas to work on from a git perspective as well. There's a single initial commit with the what you're seeing right now - where you go from here is up to you!

Everything you do here is contained within this one codespace. There is no repository on GitHub yet. If and when you’re ready you can click "Publish Branch" and we’ll create your repository and push up your project. If you were just exploring then and have no further need for this code then you can simply delete your codespace and it's gone forever.

This project was bootstrapped for you with [Vite](https://vitejs.dev/).

## Scrapy Project Overview

This repo now also contains a Scrapy deployment that targets Zyte Scrapy Cloud. The key components live under `scrapy.cfg`, `requirements.txt`, and `sports_project/`. The template spider `sports_project/spiders/sports_template.py` emits the fixed schedule and standings schemas required by our downstream ingestion jobs.

### Running Locally

1. Create a Python 3.11 virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Provide your Zyte API key via `export ZYTE_API_KEY=...` or Scrapy Cloud job args.
4. Run `scrapy crawl sports_template -a urls=https://example.com/schedule` to test locally. Add additional arguments (see below) as needed.

### Spider Arguments

- `urls`: newline-delimited list of start URLs.
- `season`: optional season label stored on each item.
- `include_past`: currently reserved for future filtering logic.
- `provider`: `maxpreps`, `sidearm`, or `both` (defaults to `both`).

### Creating Virtual Spiders in Zyte Scrapy Cloud

1. Push `main` or trigger the `Deploy to Zyte Scrapy Cloud` GitHub Action; ensure repository secrets `ZYTE_API_KEY` and `SCRAPY_CLOUD_PROJECT_ID` are set.
2. In Zyte Scrapy Cloud, open your project → *Spiders* → *Create Spider*.
3. Choose **Template** and select `sports_template`.
4. Fill the parameter form:
	- Paste one schedule URL per line into **urls**.
	- Enter an optional **season** label (e.g. `2024-25`).
	- Set **include_past** to `true` if you want historical games once logic is extended.
	- Pick the **provider** scope (`maxpreps`, `sidearm`, or `both`).
5. Save to create the virtual spider. Launch runs from the spider detail page or schedule recurring jobs.

### Running Jobs in Scrapy Cloud

- Start an on-demand job and monitor Zyte-rendered requests in the Live logs.
- Configure feed exports (CSV/JSON to S3, DynamoDB, etc.) via Zyte Cloud job arguments or project settings; the spider emits `EventItem` and `StandingItem` matching the required headers.
- Each run records `last_seen_utc` so downstream jobs can de-duplicate or update records.

## Available Scripts

In the project directory, you can run:

### `npm start`

We've already run this for you in the `Codespaces: server` terminal window below. If you need to stop the server for any reason you can just run `npm start` again to bring it back online.

Runs the app in the development mode.\
Open [http://localhost:3000/](http://localhost:3000/) in the built-in Simple Browser (`Cmd/Ctrl + Shift + P > Simple Browser: Show`) to view your running application.

The page will reload automatically when you make changes.\
You may also see any lint errors in the console.

### `npm test`

Launches the test runner in the interactive watch mode.\
See the section about [running tests](https://facebook.github.io/create-react-app/docs/running-tests) for more information.

### `npm run build`

Builds the app for production to the `build` folder.\
It correctly bundles React in production mode and optimizes the build for the best performance.

The build is minified and the filenames include the hashes.\
Your app is ready to be deployed!

See the section about [deployment](https://facebook.github.io/create-react-app/docs/deployment) for more information.

## Learn More

You can learn more in the [Vite documentation](https://vitejs.dev/guide/).

To learn Vitest, a Vite-native testing framework, go to [Vitest documentation](https://vitest.dev/guide/)

To learn React, check out the [React documentation](https://reactjs.org/).

### Code Splitting

This section has moved here: [https://sambitsahoo.com/blog/vite-code-splitting-that-works.html](https://sambitsahoo.com/blog/vite-code-splitting-that-works.html)

### Analyzing the Bundle Size

This section has moved here: [https://github.com/btd/rollup-plugin-visualizer#rollup-plugin-visualizer](https://github.com/btd/rollup-plugin-visualizer#rollup-plugin-visualizer)

### Making a Progressive Web App

This section has moved here: [https://dev.to/hamdankhan364/simplifying-progressive-web-app-pwa-development-with-vite-a-beginners-guide-38cf](https://dev.to/hamdankhan364/simplifying-progressive-web-app-pwa-development-with-vite-a-beginners-guide-38cf)

### Advanced Configuration

This section has moved here: [https://vitejs.dev/guide/build.html#advanced-base-options](https://vitejs.dev/guide/build.html#advanced-base-options)

### Deployment

This section has moved here: [https://vitejs.dev/guide/build.html](https://vitejs.dev/guide/build.html)

### Troubleshooting

This section has moved here: [https://vitejs.dev/guide/troubleshooting.html](https://vitejs.dev/guide/troubleshooting.html)
