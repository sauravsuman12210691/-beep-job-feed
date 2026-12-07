import json
from unittest import TestCase
from wsgiref.util import setup_testing_defaults
from wsgiref.validate import validator

from jobfeed.api import app
from jobfeed.feed import fresher_feed, search


def post(title, city, experience, date):
    return {
        "company": "Acme Labs", "title": title, "city": city,
        "experience": experience, "posted_on": date,
    }


class SearchTests(TestCase):
    def test_filters_and_keeps_the_newest_eligible_duplicate(self):
        jobs = [
            post("Data Analyst", "Bangalore", "3-5 years", "2026-11-15"),
            post("Data Analyst", "bangalore", "0-2 yrs", "2026-11-01"),
            post("Data Engineer", "Bengaluru", "Fresher", "2026-11-16"),
            post("DATA ANALYST", "Bengaluru", "1-3 years", "2026-11-10"),
            post("Business Analyst", "BENGALURU", "Internship", "2026-11-11"),
        ]
        result = search(iter(jobs), city=" BANGALORE ", role_contains=" ANALYST ")
        self.assertEqual([job["posted_on"] for job in result], ["2026-11-11", "2026-11-10"])
        self.assertEqual({job["city"] for job in result}, {"Bengaluru"})
        self.assertEqual(jobs[1]["city"], "bangalore")
        self.assertEqual(len(fresher_feed(jobs)), 3)

    def test_opt_out_returns_experienced_jobs(self):
        jobs = [post("Engineer", "pune", "3-5 years", "2026-11-15")]
        self.assertEqual(search(jobs), [])
        self.assertEqual(search(jobs, fresher_only=False), [dict(jobs[0], city="Pune")])


class ApiTests(TestCase):
    def request(self, query="", method="GET", path="/jobs"):
        environ = {
            "PATH_INFO": path, "SCRIPT_NAME": "",
            "REQUEST_METHOD": method, "QUERY_STRING": query,
        }
        setup_testing_defaults(environ)
        response = {}

        def start_response(status, headers, exc_info=None):
            response.update(status=int(status.split()[0]), headers=dict(headers))
            return lambda data: None

        result = validator(app)(environ, start_response)
        try:
            response["body"] = json.loads(b"".join(result))
        finally:
            result.close()
        return response

    def test_example_returns_matching_jobs_newest_first(self):
        response = self.request("city=%20PUNE%20&q=ANALYST")
        self.assertEqual(response["status"], 200)
        self.assertEqual(response["headers"]["Content-Type"], "application/json")
        jobs = response["body"]
        self.assertTrue(jobs)
        self.assertTrue(all(job["city"] == "Pune" and "analyst" in job["title"].lower() for job in jobs))
        dates = [job["posted_on"] for job in jobs]
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_no_matches_and_invalid_requests(self):
        empty = self.request("city=Atlantis")
        self.assertEqual((empty["status"], empty["body"]), (200, []))
        self.assertEqual(self.request("fresher_only=maybe")["status"], 400)
        self.assertEqual(self.request(path="/missing")["status"], 404)
        wrong_method = self.request(method="POST")
        self.assertEqual((wrong_method["status"], wrong_method["headers"]["Allow"]), (405, "GET"))

    def test_all_experience_levels_can_be_requested(self):
        all_jobs = self.request("fresher_only=false")["body"]
        freshers = self.request()["body"]
        self.assertGreater(len(all_jobs), len(freshers))
        self.assertTrue(any(job["experience"] == "5+ years" for job in all_jobs))
