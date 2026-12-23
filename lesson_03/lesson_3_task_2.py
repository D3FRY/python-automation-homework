from smartphone import Smartphone

catalog = [
    Smartphone("Apple", "iPhone 15", "+79150000001"),
    Smartphone("Samsung", "Galaxy S24", "+79150000002"),
    Smartphone("Xiaomi", "Redmi Note 13", "+79150000003"),
    Smartphone("Google", "Pixel 8", "+79150000004"),
    Smartphone("OnePlus", "12", "+79150000005"),
]

for phone in catalog:
    print(f"{phone.brand} - {phone.model}. {phone.phone_number}")
