"""
amesh
"""

import re
import unicodedata
from random import choice

import requests

import slackbot_settings as conf


def get_geo_data(place: str) -> dict[str, str] | None:
    """
    地名や住所から座標を取得する(ラッパー)
    :param place: 地名・住所・郵便番号
    :return: place: 地名, lat: 緯度, lon: 経度
    """

    geo_data = get_yahoo_geo_data(place)
    if geo_data is not None:
        return geo_data

    return get_gsi_geo_data(place)


def get_yahoo_geo_data(place: str) -> dict[str, str] | None:
    """
    地名や住所から座標を取得する(Yahoo!地図版)
    :param place: 地名・住所・郵便番号
    :return: place: 地名, lat: 緯度, lon: 経度
    """
    # 曖昧な指定に対応できるよう、3桁以上で始まっているなら郵便番号としている
    is_zip_code = re.match(r"^[0-9]{3}", place)

    if is_zip_code:
        url = "https://map.yahooapis.jp/search/zip/V1/zipCodeSearch"
    else:
        url = "https://map.yahooapis.jp/geocode/V1/geoCoder"

    res = requests.get(
        url, {"appid": conf.YAHOO_API_TOKEN, "query": place, "output": "json"}
    )

    if res.status_code != 200:
        return None

    for feature in res.json().get("Feature") or []:
        try:
            coordinates = feature["Geometry"]["Coordinates"]
            res_place = (
                feature["Property"]["Address"] if is_zip_code else feature["Name"]
            )
        except KeyError, TypeError:
            continue

        if not isinstance(res_place, str) or not res_place.strip():
            continue
        if not isinstance(coordinates, str):
            continue
        try:
            lon, lat = coordinates.split(",")
            if -180 <= float(lon) <= 180 and -90 <= float(lat) <= 90:
                return {"place": res_place, "lat": lat, "lon": lon}
        except ValueError:
            continue

    return None


def get_gsi_geo_data(place: str) -> dict[str, str] | None:
    """
    地名から座標を取得する(国土地理院版)
    場所名が完全一致で優先して返し、部分一致のうちランダム返すことでそれっぽい挙動にしている
    :param place: 地名・住所
    :return: place: 地名, lat: 緯度, lon: 経度
    """

    place = unicodedata.normalize("NFKC", place)
    res = requests.get(
        "https://msearch.gsi.go.jp/address-search/AddressSearch", {"q": place}
    )

    if res.status_code != 200:
        return None

    exactly_match_candidates = []
    partial_match_candidates = []

    for entry in res.json():
        res_place = unicodedata.normalize(
            "NFKC", entry.get("properties", {}).get("title", "")
        )
        lon, lat = entry.get("geometry", {}).get("coordinates", [None, None])
        if lon is None or lat is None:
            continue

        data = {"place": res_place, "lat": str(lat), "lon": str(lon)}

        if place == res_place:
            exactly_match_candidates.append(data)
        elif place in res_place:
            partial_match_candidates.append(data)

    for candidates in [exactly_match_candidates, partial_match_candidates]:
        if candidates:
            return choice(candidates)

    return None
