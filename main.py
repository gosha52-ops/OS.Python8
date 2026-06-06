import os
import folium
import requests
from dotenv import load_dotenv
from pprint import pprint
from geopy import distance
from flask import Flask
import json


def read_json_file():
    with open('charging_stations_by.json', 'r') as file:
        charging_stations = json.load(file)
    return charging_stations


def get_coordinates(apikey, address):
    url = "https://geocode-maps.yandex.ru/1.x"
    params = {
        "geocode": address,
        "apikey": apikey,
        "format": "json"
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    geo_objects = response.json()['response']['GeoObjectCollection']['featureMember']
    
    if not geo_objects:
        return None
    
    location = geo_objects[0]['GeoObject']['Point']['pos']
    longitude, latitude = location.split(" ")

    return latitude, longitude


def start_server():
    with open('index.html') as file:
        return file.read()

 
def main():
    load_dotenv()
    key = os.getenv("API_KEY")
    location = input("Где вы находитесь? ")
    coordination = get_coordinates(key,location)
    charging_stations = read_json_file()

    all_info_station = []
    for charging_station in charging_stations:
        station_name = charging_station['name']
        latitude = charging_station["latitude"]
        longitude = charging_station['longitude']
        coord_station = latitude,longitude
        dist = distance.distance(coordination,coord_station).km
        info_station = {
            "title": station_name,
            "distance": dist,
            "latitude": latitude,
            "longitude": longitude
        }
        all_info_station.append(info_station)
    sorted_station = sorted(all_info_station, key=lambda x: x['distance'])[:15]
    m = folium.Map(coordination, zoom_start=12)
    for station in sorted_station:
        folium.Marker(
            location=[station["latitude"],station["longitude"]],
            tooltip="Click me!",
            popup="Mt. Hood Meadows",
            icon=folium.Icon(icon="cloud"),
        ).add_to(m)
        m.save("index.html")
    app = Flask(__name__)
    app.add_url_rule('/','station_map', start_server)
    app.run(port= 5001)


if __name__ == '__main__':
    main()