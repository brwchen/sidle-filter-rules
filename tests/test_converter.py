import collections, importlib.util, os, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("convertir", os.path.join(HERE, "..", "converter", "convertir.py"))
conv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(conv)


def convert(rule):
    return conv.regle_reseau(rule, collections.Counter())


class ConverterTests(unittest.TestCase):
    def test_mixed_domain_restriction_is_dropped_not_broadened(self):
        with self.assertRaises(conv.Ignore):
            convert("||ads.example^$script,domain=example.com|~shop.example.com")

    def test_negated_only_domains_become_unless_domain(self):
        _, rules = convert("||x.com^$domain=~a.com|~b.com")
        self.assertEqual(rules[0]["trigger"]["unless-domain"], ["*a.com", "*b.com"])

    def test_unrepresentable_negated_domain_is_dropped(self):
        with self.assertRaises(conv.Ignore):
            convert("||x.com^$domain=~a.com|~b.*")

    def test_trailing_separator_matches_separator_or_end(self):
        _, rules = convert("/openrtb2/auction^$xmlhttprequest")
        filters = [r["trigger"]["url-filter"] for r in rules]
        self.assertEqual(len(filters), 2)
        self.assertTrue(any(f.endswith("$") for f in filters))
        self.assertTrue(any("[^a-zA-Z0-9_.%-]" in f for f in filters))

    def test_ping_rule_is_dropped_instead_of_blocking_every_fetch(self):
        with self.assertRaises(conv.Ignore):
            convert("*$ping,third-party")

    def test_catch_all_pattern_without_domain_is_refused(self):
        with self.assertRaises(conv.Ignore):
            convert("$third-party,xmlhttprequest")

    def test_catch_all_pattern_restricted_to_a_domain_is_kept(self):
        _, rules = convert("$third-party,xmlhttprequest,domain=opensubtitles.org")
        self.assertEqual(rules[0]["trigger"]["if-domain"], ["*opensubtitles.org"])

    def test_exception_stays_an_exception(self):
        kind, rules = convert("@@||example.com/ads/$script")
        self.assertEqual(kind, "exception")
        self.assertEqual(rules[0]["action"]["type"], "ignore-previous-rules")


if __name__ == "__main__":
    unittest.main()
