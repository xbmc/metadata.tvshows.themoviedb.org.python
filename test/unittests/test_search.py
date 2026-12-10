"""The show a search picks first, which Kodi takes for the folder's show."""
import unittest
import unittest.mock as mock

from test.unittests.kodi_stubs import Addon


def hit(show_id, name, aired):
    return {'id': show_id, 'name': name, 'original_name': name, 'first_air_date': aired,
            'origin_country': ['GB'], 'overview': '', 'poster_path': '/p.jpg', 'popularity': 1.0}


class TestSearch(unittest.TestCase):
    def setUp(self):
        self.addon = Addon(self)

    def find(self, results, title, year=''):
        """The shows a search lists, best first, TMDB answering with these results"""
        with mock.patch.object(self.addon.tmdb.TmdbApi, 'search_shows', return_value=results):
            return self.addon.call('find', title=title, year=year)['items']

    def test_names_differing_only_in_punctuation_keep_tmdbs_order(self):
        # TMDB lists the show before a sparse duplicate named as the folder is
        show = hit(1523, 'Chef', '1993-01-28')
        duplicate = hit(305265, 'Chef!', '1993-01-28')
        self.assertEqual(self.find([show, duplicate], 'Chef!', '1993'), ['1523', '305265'])
        self.assertEqual(self.find([duplicate, show], 'Chef!', '1993'), ['305265', '1523'])

    def test_a_name_without_punctuation_finds_the_show(self):
        found = self.find([hit(45493, 'Mash Up', '2012-10-10'), hit(918, 'M*A*S*H', '1972-09-17')],
                          'MASH', '1972')
        self.assertEqual(found[0], '918')

    def test_a_name_without_accents_finds_the_show(self):
        found = self.find([hit(1, 'Pokemon Stories', '1999-01-01'), hit(2, 'Pokémon', '1997-04-01')],
                          'Pokemon')
        self.assertEqual(found[0], '2')

    def test_the_whole_name_ranks_above_a_longer_one(self):
        found = self.find([hit(1, 'Ghosts of the Past', '2019-01-01'), hit(2, 'Ghosts', '2019-04-15')],
                          'Ghosts', '2019')
        self.assertEqual(found[0], '2')
