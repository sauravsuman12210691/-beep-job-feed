# job-feed-starter (practice repo for a hiring task)

A small Python API for 325 fictional job posts. It runs on Python 3.9+ with no runtime dependencies.

```sh
python -m pip install pytest
python -m pytest -q
python -m jobfeed.api
```

```sh
curl 'http://localhost:8000/jobs?city=Pune&q=analyst'
```

`GET /jobs` returns a JSON array sorted by `posted_on`, newest first. With no filters it returns the fresher feed.

| Query parameter | Behavior |
| --- | --- |
| `city` | Optional exact match after trimming, case normalization, and alias resolution. |
| `q` | Optional case-insensitive substring match on the job title. |
| `fresher_only` | Defaults to `true`, which requires a minimum of zero or one years. Set to `false` to include all experience levels. |

Blank city and title filters are ignored. Matches are deduplicated by company, title, and normalized city, keeping the newest qualifying listing. No matches return `200` with `[]`. An invalid `fresher_only` value returns `400`.

For a hosted deployment, serve the WSGI callable `jobfeed.api:app` and include `data/jobs.json`. The local runner accepts a `PORT` environment variable.

With the server running, the saved Postman check can be run with `postman collection run postman/collections/job-feed`.
