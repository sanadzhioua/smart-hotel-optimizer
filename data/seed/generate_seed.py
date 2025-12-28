"""
Seed Data Generator for Demo Purposes
Generates realistic hotel data for testing and demonstrations.
"""

import random
from datetime import date, timedelta
from typing import List, Dict


# Tunisian cities and hotel names
CITIES = ["Tunis", "Sousse", "Hammamet", "Djerba", "Monastir", "Sfax", "Tozeur", "Bizerte"]

HOTEL_PREFIXES = ["Grand", "Royal", "Palm", "Golden", "Mediterranean", "Azur", "Étoile", "Prestige"]
HOTEL_SUFFIXES = ["Hotel", "Resort", "Palace", "Beach", "Plaza", "Inn", "Suites"]

FIRST_NAMES = ["Mohamed", "Ahmed", "Youssef", "Ali", "Omar", "Karim", "Sami", "Nabil", 
               "Fatma", "Amira", "Leila", "Salma", "Nour", "Yasmine", "Ines", "Maryam",
               "Jean", "Pierre", "Marie", "Sophie", "Lucas", "Emma", "Thomas", "Léa"]

LAST_NAMES = ["Ben Ali", "Trabelsi", "Gharbi", "Bouzid", "Mansouri", "Chaabani", "Feki",
              "Martin", "Bernard", "Dubois", "Laurent", "Moreau", "Simon", "Michel"]

COUNTRIES = ["Tunisie", "France", "Allemagne", "Italie", "Royaume-Uni", "Belgique", "Suisse", "Algérie", "Libye"]


def generate_hotel_name() -> str:
    """Generate a random hotel name."""
    return f"{random.choice(HOTEL_PREFIXES)} {random.choice(HOTEL_SUFFIXES)}"


def generate_guest_name() -> str:
    """Generate a random guest name."""
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def generate_phone() -> str:
    """Generate a Tunisian phone number."""
    return f"+216 {random.randint(20, 99)} {random.randint(100, 999)} {random.randint(100, 999)}"


def generate_seed_hotel() -> Dict:
    """Generate a sample hotel."""
    city = random.choice(CITIES)
    return {
        "name": generate_hotel_name(),
        "description": f"Hôtel de luxe situé au cœur de {city}, offrant une vue imprenable et des services de qualité.",
        "stars": random.randint(3, 5),
        "address": f"{random.randint(1, 100)} Avenue Habib Bourguiba",
        "city": city,
        "postal_code": f"{random.randint(1000, 9999)}",
        "country": "Tunisie",
        "phone": generate_phone(),
        "email": f"contact@{generate_hotel_name().lower().replace(' ', '')}.tn",
    }


def generate_seed_rooms(hotel_id: int) -> List[Dict]:
    """Generate sample rooms for a hotel."""
    room_types = [
        {"name": "Chambre Standard", "type": "single", "base_price": 80, "max_occupancy": 1, "count": 10},
        {"name": "Chambre Double", "type": "double", "base_price": 120, "max_occupancy": 2, "count": 20},
        {"name": "Chambre Twin", "type": "twin", "base_price": 130, "max_occupancy": 2, "count": 8},
        {"name": "Suite Junior", "type": "suite", "base_price": 200, "max_occupancy": 3, "count": 5},
        {"name": "Suite Familiale", "type": "family", "base_price": 280, "max_occupancy": 4, "count": 2},
    ]
    
    rooms = []
    for rt in room_types:
        rooms.append({
            "hotel_id": hotel_id,
            "name": rt["name"],
            "room_type": rt["type"],
            "base_price": rt["base_price"] + random.randint(-10, 20),
            "min_price": rt["base_price"] * 0.7,
            "max_price": rt["base_price"] * 1.5,
            "max_occupancy": rt["max_occupancy"],
            "room_count": rt["count"],
            "amenities": {
                "wifi": True,
                "tv": True,
                "climatisation": True,
                "minibar": rt["type"] in ["suite", "family"],
                "balcon": random.choice([True, False]),
            }
        })
    
    return rooms


def generate_seed_reservations(
    rooms: List[Dict],
    days_back: int = 365,
    avg_per_day: int = 3
) -> List[Dict]:
    """Generate sample reservations."""
    reservations = []
    sources = ["direct", "booking", "expedia", "airbnb", "phone", "walkin"]
    source_weights = [0.35, 0.30, 0.15, 0.10, 0.05, 0.05]
    
    start_date = date.today() - timedelta(days=days_back)
    
    for day_offset in range(days_back + 30):  # Include future reservations
        current_date = start_date + timedelta(days=day_offset)
        
        # Seasonal variation
        month = current_date.month
        if month in [6, 7, 8, 9]:  # High season
            daily_count = random.randint(avg_per_day, avg_per_day + 3)
        elif month in [12, 1, 2]:  # Low season
            daily_count = random.randint(1, avg_per_day)
        else:
            daily_count = random.randint(avg_per_day - 1, avg_per_day + 1)
        
        # Weekend boost
        if current_date.weekday() >= 4:
            daily_count += random.randint(0, 2)
        
        for _ in range(daily_count):
            room = random.choice(rooms)
            nights = random.choices([1, 2, 3, 4, 5, 7], weights=[0.1, 0.3, 0.25, 0.15, 0.1, 0.1])[0]
            source = random.choices(sources, weights=source_weights)[0]
            
            # Commission based on source
            commission = 0
            if source == "booking":
                commission = room["base_price"] * nights * 0.15
            elif source == "expedia":
                commission = room["base_price"] * nights * 0.18
            elif source == "airbnb":
                commission = room["base_price"] * nights * 0.12
            
            reservations.append({
                "room_id": room.get("id", 1),
                "guest_name": generate_guest_name(),
                "guest_email": f"guest{random.randint(1000, 9999)}@example.com",
                "guest_phone": generate_phone(),
                "guest_country": random.choice(COUNTRIES),
                "adults": random.randint(1, room["max_occupancy"]),
                "children": random.randint(0, 2) if room["max_occupancy"] > 2 else 0,
                "check_in": current_date,
                "check_out": current_date + timedelta(days=nights),
                "room_price_per_night": room["base_price"],
                "total_price": room["base_price"] * nights,
                "source": source,
                "commission": commission if commission > 0 else None,
                "status": "checked_out" if current_date < date.today() - timedelta(days=nights) else 
                         "checked_in" if current_date <= date.today() else "confirmed"
            })
    
    return reservations


def generate_promotional_offers(hotel_id: int) -> List[Dict]:
    """Generate sample promotional offers."""
    today = date.today()
    
    return [
        {
            "hotel_id": hotel_id,
            "code": "DIRECT10",
            "name": "Réduction Direct",
            "description": "10% de réduction pour toute réservation directe",
            "discount_percent": 10,
            "valid_from": today,
            "valid_until": today + timedelta(days=90),
            "min_nights": 2,
            "is_active": True
        },
        {
            "hotel_id": hotel_id,
            "code": "EARLY20",
            "name": "Early Bird",
            "description": "20% de réduction pour réservation 30 jours à l'avance",
            "discount_percent": 20,
            "valid_from": today,
            "valid_until": today + timedelta(days=180),
            "min_nights": 3,
            "min_advance_days": 30,
            "is_active": True
        },
        {
            "hotel_id": hotel_id,
            "code": "SUMMER25",
            "name": "Offre Été",
            "description": "25% de réduction pour les séjours en juillet-août",
            "discount_percent": 25,
            "valid_from": date(today.year, 7, 1),
            "valid_until": date(today.year, 8, 31),
            "min_nights": 5,
            "is_active": True
        },
        {
            "hotel_id": hotel_id,
            "code": "WEEKEND15",
            "name": "Escapade Week-end",
            "description": "15% de réduction pour séjour vendredi-dimanche",
            "discount_percent": 15,
            "valid_from": today,
            "valid_until": today + timedelta(days=60),
            "min_nights": 2,
            "is_active": True
        },
    ]


def generate_all_seed_data() -> Dict:
    """Generate all seed data for a demo hotel."""
    hotel = generate_seed_hotel()
    hotel["id"] = 1
    
    rooms = generate_seed_rooms(hotel["id"])
    for i, room in enumerate(rooms):
        room["id"] = i + 1
    
    reservations = generate_seed_reservations(rooms, days_back=365, avg_per_day=3)
    offers = generate_promotional_offers(hotel["id"])
    
    return {
        "hotel": hotel,
        "rooms": rooms,
        "reservations": reservations,
        "offers": offers,
        "stats": {
            "total_rooms": sum(r["room_count"] for r in rooms),
            "total_reservations": len(reservations),
            "total_offers": len(offers)
        }
    }


if __name__ == "__main__":
    import json
    
    data = generate_all_seed_data()
    
    print(f"Generated seed data:")
    print(f"  - Hotel: {data['hotel']['name']} ({data['hotel']['city']})")
    print(f"  - Rooms: {len(data['rooms'])} types, {data['stats']['total_rooms']} total")
    print(f"  - Reservations: {data['stats']['total_reservations']}")
    print(f"  - Offers: {data['stats']['total_offers']}")
    
    # Save to JSON
    with open("seed_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    
    print("\nSeed data saved to seed_data.json")
