"""
位置情報の検索テスト
"""

import json
import unittest

import responses

import slackbot_settings as conf
from library.geo import get_geo_data, get_gsi_geo_data, get_yahoo_geo_data


def set_yahoo_mock(
    place: str, mocker: responses.RequestsMock, is_zip_code: bool, content=None
):
    """
    Mockを設定する
    :param place: 地名・住所・郵便番号
    :param mocker: requestsのMocker
    :param is_zip_code: 郵便番号かどうか
    :param content: req.contentの内容
    """
    if content is None:
        content = {}

    params = {"appid": conf.YAHOO_API_TOKEN, "query": place, "output": "json"}

    if is_zip_code:
        url = "https://map.yahooapis.jp/search/zip/V1/zipCodeSearch"
    else:
        url = "https://map.yahooapis.jp/geocode/V1/geoCoder"

    mocker.get(
        url,
        body=json.dumps(content).encode(),
        match=[responses.matchers.query_param_matcher(params)],
    )


class TestGetYahooGeoData(unittest.TestCase):
    """
    get_yahoo_geo_dataのテスト
    """

    def test_valid_place(self):
        """正しい地名を指定した場合"""
        with responses.RequestsMock(assert_all_requests_are_fired=False) as mocker:
            place = "長野"
            result = {
                "place": "長野県長野市",
                "lat": "36.64858580",
                "lon": "138.19477310",
            }
            content = {
                "Feature": [
                    {
                        "Name": result["place"],
                        "Geometry": {
                            "Coordinates": ",".join([result["lon"], result["lat"]])
                        },
                    }
                ]
            }
            set_yahoo_mock(place, mocker, False, content)
            self.assertEqual(get_yahoo_geo_data(place), result)

    def test_valid_zip_code(self):
        """正しい郵便番号を指定した場合"""
        with responses.RequestsMock(assert_all_requests_are_fired=False) as mocker:
            place = "380-8512"
            result = {
                "place": "長野県長野市大字鶴賀緑町１６１３番地",
                "lat": "36.64858859",
                "lon": "138.19424819",
            }
            content = {
                "Feature": [
                    {
                        "Geometry": {
                            "Coordinates": ",".join([result["lon"], result["lat"]])
                        },
                        "Property": {"Address": result["place"]},
                    }
                ]
            }
            set_yahoo_mock(place, mocker, True, content)
            self.assertEqual(get_yahoo_geo_data(place), result)

    def test_skip_incomplete_candidates(self):
        """最初の候補が不完全でも後続の有効な候補を使う"""
        content = {
            "Feature": [
                {"Geometry": {"Coordinates": "139,35"}},
                {"Geometry": None},
                {"Name": "  ", "Geometry": {"Coordinates": "139,35"}},
                {"Name": "東京", "Geometry": {"Coordinates": "139"}},
                {"Name": "東京", "Geometry": {"Coordinates": "null,35"}},
                {"Name": "東京", "Geometry": {"Coordinates": "139,35"}},
            ]
        }
        with responses.RequestsMock() as mocker:
            set_yahoo_mock("東京", mocker, False, content)
            self.assertEqual(
                get_geo_data("東京"), {"place": "東京", "lat": "35", "lon": "139"}
            )

    def test_incomplete_zip_code_falls_back_to_gsi(self):
        """郵便番号の座標が欠けていれば国土地理院の検索結果を使う"""
        place = "380-8512"
        content = {
            "Feature": [
                {"Property": None, "Geometry": {"Coordinates": "138,36"}},
                {
                    "Property": {"Address": "長野市"},
                    "Geometry": {"Coordinates": "138,"},
                },
            ]
        }
        with responses.RequestsMock() as mocker:
            set_yahoo_mock(place, mocker, True, content)
            candidate = {
                "properties": {"title": place},
                "geometry": {"coordinates": [138, 36]},
            }
            set_gsi_mock(place, mocker, [candidate])
            self.assertEqual(
                get_geo_data(place), {"place": place, "lat": "36", "lon": "138"}
            )

    def test_invalid_place(self):
        """正しくない地名を指定した場合"""
        with responses.RequestsMock(assert_all_requests_are_fired=False) as mocker:
            place = "hoge"
            set_yahoo_mock(place, mocker, False)
            self.assertIsNone(get_yahoo_geo_data(place))


def set_gsi_mock(place: str, mocker: responses.RequestsMock, content=None):
    """
    国土地理院用のMockを設定する
    :param place: 地名
    :param mocker: requestsのMocker
    :param content: req.contentの内容
    """
    if content is None:
        content = {}

    mocker.get(
        "https://msearch.gsi.go.jp/address-search/AddressSearch",
        body=json.dumps(content).encode(),
        match=[responses.matchers.query_param_matcher({"q": place})],
    )


class TestGetGsiGeoData(unittest.TestCase):
    """
    get_gsi_geo_dataのテスト
    """

    def test_valid_place(self):
        """完全一致のある地名を指定した場合"""

        with responses.RequestsMock(assert_all_requests_are_fired=False) as mocker:
            place = "高ボッチ山"
            result = {
                "place": "高ボッチ山",
                "lat": "138.040319506908",
                "lon": "36.1321653109996",
            }
            content = [
                {
                    "geometry": {
                        "coordinates": [140.37767, 35.885433],
                        "type": "Point",
                    },
                    "type": "Feature",
                    "properties": {"addressCode": "", "title": "千葉県成田市高"},
                },
                {
                    "geometry": {
                        "coordinates": [140.560532, 35.681522],
                        "type": "Point",
                    },
                    "type": "Feature",
                    "properties": {"addressCode": "", "title": "千葉県匝瑳市高"},
                },
                {
                    "geometry": {
                        "coordinates": [135.702744, 34.553802],
                        "type": "Point",
                    },
                    "type": "Feature",
                    "properties": {"addressCode": "", "title": "奈良県香芝市高"},
                },
                {
                    "geometry": {
                        "coordinates": [result["lon"], result["lat"]],
                        "type": "Point",
                    },
                    "type": "Feature",
                    "properties": {
                        "addressCode": "20204",
                        "title": result["place"],
                        "dataSource": "4",
                    },
                },
                {
                    "geometry": {
                        "coordinates": [138.032837199722, 36.1328983561111],
                        "type": "Point",
                    },
                    "type": "Feature",
                    "properties": {
                        "addressCode": "20215",
                        "title": "高ボッチ牧場",
                        "dataSource": "1",
                    },
                },
            ]
            set_gsi_mock(place, mocker, content)
            self.assertEqual(get_gsi_geo_data(place), result)

    def test_valid_full_width_place(self):
        """完全一致のある地名 (APIからの取得結果は全角) を指定した場合"""

        with responses.RequestsMock(assert_all_requests_are_fired=False) as mocker:
            place = "岡谷JCT"
            result = {
                "place": "岡谷JCT",
                "lat": "36.0516068611111",
                "lon": "138.043510944444",
            }
            content = [
                {
                    "geometry": {
                        "coordinates": [138.049454, 36.066944],
                        "type": "Point",
                    },
                    "type": "Feature",
                    "properties": {"addressCode": "", "title": "長野県岡谷市"},
                },
                {
                    "geometry": {
                        "coordinates": [133.773621, 34.651913],
                        "type": "Point",
                    },
                    "type": "Feature",
                    "properties": {"addressCode": "", "title": "岡山県総社市岡谷"},
                },
                {
                    "geometry": {
                        "coordinates": [138.043510944444, 36.0516068611111],
                        "type": "Point",
                    },
                    "type": "Feature",
                    "properties": {
                        "addressCode": "20204",
                        "title": "岡谷ＪＣＴ",
                        "dataSource": "1",
                    },
                },
            ]
            set_gsi_mock(place, mocker, content)
            self.assertEqual(get_gsi_geo_data(place), result)

    def test_invalid_place(self):
        """正しくない地名を指定した場合"""
        with responses.RequestsMock(assert_all_requests_are_fired=False) as mocker:
            place = "hoge"
            set_gsi_mock(place, mocker)
            self.assertIsNone(get_gsi_geo_data(place))


if __name__ == "__main__":
    unittest.main()
