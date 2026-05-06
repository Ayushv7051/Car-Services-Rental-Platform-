with open('index.html', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'user-rental-list' in line:
            print("INDEX.HTML", i, line.strip())

with open('rental.html', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'booking-requests-list' in line:
            print("RENTAL.HTML", i, line.strip())
