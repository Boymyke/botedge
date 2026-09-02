import os
import httpx
from typing import List, Dict, Any

GOOGLE_MAPS_API_KEY = os.environ.get("GOOGLE_MAPS_API_KEY", "AIzaSyASVs0dSET6DgWUvMZpl4sfTNv_Ff31m1w")


async def geocode_address(address: str) -> Dict[str, Any]:
    if GOOGLE_MAPS_API_KEY and not GOOGLE_MAPS_API_KEY.startswith("YOUR_"):
        url = "https://maps.googleapis.com/maps/api/geocode/json"
        params = {"address": address, "key": GOOGLE_MAPS_API_KEY}
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(url, params=params)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == "OK" and data.get("results"):
                    loc = data["results"][0]["geometry"]["location"]
                    return {
                        "lat": loc["lat"],
                        "lng": loc["lng"],
                        "display_name": data["results"][0].get("formatted_address", address)
                    }
        except Exception:
            pass

    headers = {"User-Agent": "BOTEDGE-MCP-Client/1.0"}
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": address, "format": "json", "limit": 1}
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params, headers=headers)
        if resp.status_code == 200:
            data = resp.json()
            if data:
                return {
                    "lat": float(data[0]["lat"]),
                    "lng": float(data[0]["lon"]),
                    "display_name": data[0].get("display_name", address)
                }
    except Exception as e:
        return {"error": f"Geocoding failed: {str(e)}"}
    return {"error": f"Address '{address}' could not be geocoded."}


async def get_directions(origin: str, destination: str, mode: str = "driving") -> Dict[str, Any]:
    orig_geo = await geocode_address(origin)
    dest_geo = await geocode_address(destination)

    if "error" in orig_geo:
        return {"error": f"Origin geocoding failed: {orig_geo['error']}"}
    if "error" in dest_geo:
        return {"error": f"Destination geocoding failed: {dest_geo['error']}"}

    lat1, lng1 = orig_geo["lat"], orig_geo["lng"]
    lat2, lng2 = dest_geo["lat"], dest_geo["lng"]

    if GOOGLE_MAPS_API_KEY and not GOOGLE_MAPS_API_KEY.startswith("YOUR_"):
        url = "https://maps.googleapis.com/maps/api/directions/json"
        google_mode = "driving"
        if mode == "walking":
            google_mode = "walking"
        elif mode == "bicycling":
            google_mode = "bicycling"
        elif mode == "transit":
            google_mode = "transit"

        params = {
            "origin": f"{lat1},{lng1}",
            "destination": f"{lat2},{lng2}",
            "mode": google_mode,
            "key": GOOGLE_MAPS_API_KEY
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(url, params=params)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == "OK" and data.get("routes"):
                    leg = data["routes"][0]["legs"][0]
                    steps = []
                    for step in leg.get("steps", []):
                        steps.append(step.get("html_instructions", ""))
                    return {
                        "origin": orig_geo["display_name"],
                        "destination": dest_geo["display_name"],
                        "distance": leg.get("distance", {}).get("text", ""),
                        "duration": leg.get("duration", {}).get("text", ""),
                        "steps": steps,
                        "provider": "google_maps"
                    }
        except Exception:
            pass

    osrm_mode = "car"
    if mode == "walking":
        osrm_mode = "foot"
    elif mode == "bicycling":
        osrm_mode = "bike"

    url = f"https://router.project-osrm.org/route/v1/{osrm_mode}/{lng1},{lat1};{lng2},{lat2}"
    params = {"overview": "false", "steps": "true"}
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("code") == "Ok" and data.get("routes"):
                route = data["routes"][0]
                legs = route.get("legs", [])
                steps = []
                if legs:
                    for step in legs[0].get("steps", []):
                        name = step.get("name", "")
                        maneuver = step.get("maneuver", {}).get("type", "")
                        modifier = step.get("maneuver", {}).get("modifier", "")
                        inst = f"{maneuver} {modifier} onto {name}".strip()
                        steps.append(inst)
                return {
                    "origin": orig_geo["display_name"],
                    "destination": dest_geo["display_name"],
                    "distance": f"{round(route.get('distance', 0) / 1000, 2)} km",
                    "duration": f"{round(route.get('duration', 0) / 60, 1)} mins",
                    "steps": steps,
                    "provider": "openstreetmap_osrm"
                }
    except Exception as e:
        return {"error": f"OSRM routing failed: {str(e)}"}

    return {"error": "Directions lookup failed."}


async def search_nearby(location: str, keyword: str, radius: int = 1500) -> List[Dict[str, Any]]:
    geo = await geocode_address(location)
    if "error" in geo:
        return [{"error": f"Location geocoding failed: {geo['error']}"}]

    lat, lng = geo["lat"], geo["lng"]

    if GOOGLE_MAPS_API_KEY and not GOOGLE_MAPS_API_KEY.startswith("YOUR_"):
        url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
        params = {
            "location": f"{lat},{lng}",
            "radius": radius,
            "keyword": keyword,
            "key": GOOGLE_MAPS_API_KEY
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(url, params=params)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == "OK":
                    places = []
                    for item in data.get("results", [])[:10]:
                        places.append({
                            "name": item.get("name"),
                            "address": item.get("vicinity"),
                            "rating": item.get("rating"),
                            "provider": "google_places"
                        })
                    return places
        except Exception:
            pass

    url = "https://overpass-api.de/api/interpreter"
    overpass_query = (
        f'[out:json];'
        f'('
        f'  node["amenity"](around:{radius},{lat},{lng});'
        f'  way["amenity"](around:{radius},{lat},{lng});'
        f');'
        f'out body 15;'
    )
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(url, data={"data": overpass_query})
        if resp.status_code == 200:
            data = resp.json()
            elements = data.get("elements", [])
            places = []
            clean_keyword = keyword.lower()
            for el in elements:
                tags = el.get("tags", {})
                name = tags.get("name")
                amenity = tags.get("amenity", "")
                if name and (clean_keyword in name.lower() or clean_keyword in amenity.lower()):
                    places.append({
                        "name": name,
                        "address": tags.get("addr:street", amenity.capitalize()),
                        "rating": None,
                        "provider": "openstreetmap_overpass"
                    })
            return places
    except Exception as e:
        return [{"error": f"Overpass Places search failed: {str(e)}"}]

    return []


async def get_place_details(place_name: str) -> Dict[str, Any]:
    if GOOGLE_MAPS_API_KEY and not GOOGLE_MAPS_API_KEY.startswith("YOUR_"):
        search_url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
        search_params = {"query": place_name, "key": GOOGLE_MAPS_API_KEY}
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(search_url, params=search_params)
            if resp.status_code == 200:
                search_data = resp.json()
                results = search_data.get("results", [])
                if results:
                    place_id = results[0].get("place_id")
                    if place_id:
                        details_url = "https://maps.googleapis.com/maps/api/place/details/json"
                        details_params = {
                            "place_id": place_id,
                            "fields": "name,formatted_address,formatted_phone_number,rating,website,opening_hours,reviews",
                            "key": GOOGLE_MAPS_API_KEY
                        }
                        async with httpx.AsyncClient(timeout=10.0) as client:
                            details_resp = await client.get(details_url, params=details_params)
                        if details_resp.status_code == 200:
                            details_data = details_resp.json()
                            result = details_data.get("result", {})
                            reviews = []
                            for r in result.get("reviews", [])[:3]:
                                reviews.append({
                                    "author": r.get("author_name"),
                                    "rating": r.get("rating"),
                                    "text": r.get("text", "")[:120]
                                })
                            return {
                                "name": result.get("name"),
                                "address": result.get("formatted_address"),
                                "phone_number": result.get("formatted_phone_number"),
                                "rating": result.get("rating"),
                                "website": result.get("website"),
                                "open_now": result.get("opening_hours", {}).get("open_now") if result.get("opening_hours") else None,
                                "reviews": reviews,
                                "provider": "google_places_details"
                            }
        except Exception:
            pass

    geo = await geocode_address(place_name)
    if "error" not in geo:
        return {
            "name": place_name,
            "address": geo.get("display_name"),
            "phone_number": None,
            "rating": None,
            "website": None,
            "open_now": None,
            "reviews": [],
            "provider": "nominatim_fallback"
        }
    return {"error": f"Place '{place_name}' details could not be retrieved."}


async def get_distance_matrix(origins: List[str], destinations: List[str], mode: str = "driving") -> Dict[str, Any]:
    if GOOGLE_MAPS_API_KEY and not GOOGLE_MAPS_API_KEY.startswith("YOUR_"):
        url = "https://maps.googleapis.com/maps/api/distancematrix/json"
        google_mode = "driving"
        if mode == "walking":
            google_mode = "walking"
        elif mode == "bicycling":
            google_mode = "bicycling"
        elif mode == "transit":
            google_mode = "transit"
        params = {
            "origins": "|".join(origins),
            "destinations": "|".join(destinations),
            "mode": google_mode,
            "key": GOOGLE_MAPS_API_KEY
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(url, params=params)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == "OK":
                    rows = []
                    for r in data.get("rows", []):
                         elements = []
                         for el in r.get("elements", []):
                              elements.append({
                                  "status": el.get("status"),
                                  "distance": el.get("distance", {}).get("text", ""),
                                  "duration": el.get("duration", {}).get("text", "")
                              })
                         rows.append({"elements": elements})
                    return {
                        "origin_addresses": data.get("origin_addresses"),
                        "destination_addresses": data.get("destination_addresses"),
                        "rows": rows,
                        "provider": "google_distance_matrix"
                    }
        except Exception:
            pass

    results = []
    for origin in origins:
        row_elements = []
        for dest in destinations:
            route = await get_directions(origin, dest, mode)
            if "error" not in route:
                row_elements.append({
                    "status": "OK",
                    "distance": route.get("distance"),
                    "duration": route.get("duration")
                })
            else:
                row_elements.append({
                    "status": "NOT_FOUND",
                    "distance": "",
                    "duration": ""
                })
        results.append({"elements": row_elements})

    return {
        "origin_addresses": origins,
        "destination_addresses": destinations,
        "rows": results,
        "provider": "osrm_distance_matrix_fallback"
    }
