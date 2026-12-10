"""The statement collector keeps a member's own words and nobody else's."""
import unittest

from floorrecord import statements as S

PAGE = """
[Congressional Record Volume 172, Number 180 (Monday, November 30, 2026)]
[House]
[Page H6364]
From the Congressional Record Online




                      A BILL ABOUT TARIFFS

  Mr. LUCAS. Mr. Speaker, I yield to the gentleman from Oklahoma, Congressman
Tedford.
  Mr. TEDFORD. Mr. Speaker, I rise because tariffs raise prices for
families in my district. Mr. Speaker, that is the whole point.

[[Page H6365]]

I ask my colleagues to vote no.
  Mr. LUCAS. Mr. Speaker, I yield back.
"""
TOPICS = [{"key": "tariffs", "name": "Tariffs", "phrases": ["tariff"]}]
TEDFORD = {"last": "Tedford", "first": "Mark", "state": "OK", "chamber": "House"}


class Statements(unittest.TestCase):
    def test_only_the_members_own_turn_is_kept(self):
        turns = S.turns_on_page(PAGE, TEDFORD)
        self.assertEqual(len(turns), 1)
        self.assertTrue(turns[0].startswith("Mr. Speaker, I rise because tariffs"))
        self.assertTrue(turns[0].endswith("vote no."))
        self.assertNotIn("yield back", turns[0])
        self.assertNotIn("[[Page", turns[0])

    def test_a_mention_by_someone_else_is_not_his_statement(self):
        self.assertEqual(S.turns_on_page(PAGE, dict(TEDFORD, last="Cole")), [])

    def test_sorting_shows_the_sentence_that_matched(self):
        text = S.turns_on_page(PAGE, TEDFORD)[0]
        self.assertEqual(S.topics_for(text, TOPICS, S.page_title(PAGE)), ["tariffs"])
        self.assertIn("tariffs raise prices", S.why(text, TOPICS)["tariffs"])

    def test_tributes_are_not_sorted(self):
        self.assertEqual(S.topics_for("He worked on tariffs for years.", TOPICS, "HONORING JOHN SMITH"), [])

    def test_bluesky_reposts_are_left_out(self):
        feed = {"feed": [
            {"post": {"uri": "at://did:x/app.bsky.feed.post/abc", "author": {"handle": "rep.example"}, "record": {"text": "Tariffs are a tax.", "createdAt": "2027-01-05T10:00:00Z"}}},
            {"reason": {"$type": "repost"}, "post": {"uri": "at://did:y/app.bsky.feed.post/zzz", "author": {"handle": "other.example"}, "record": {"text": "Someone else", "createdAt": "2027-01-05T11:00:00Z"}}}]}
        real_fetch, real_read = S.fetch, S.read_json
        S.fetch = lambda *a, **k: __import__("json").dumps(feed).encode()
        S.read_json = lambda path, default=None: {"T000493": "rep.example"}
        try:
            got = S.collect_bluesky({"T000493": TEDFORD}, TOPICS)
        finally:
            S.fetch, S.read_json = real_fetch, real_read
        self.assertEqual([i["url"] for i in got["T000493"]], ["https://bsky.app/profile/rep.example/post/abc"])
        self.assertEqual(got["T000493"][0]["topics"], ["tariffs"])


if __name__ == "__main__":
    unittest.main()
