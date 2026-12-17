## Car Rental Buisness

A small menu-driven Python program for a daily car rental business.
Customers have a short menu, the admin can run the business: sales report
saved as sales.json and a Setup menu. Data is saved in CSV and JSON
files.

## Run

cd car-rental-daily
python main.py  
First start: you give the business a name and currency,
create the admin account (no default password) and 5 cars are added.


Menus

| User | Options |
| Customer | 1 Rent a car - only free cars, price and total, confirms

2 My rentals` - only their own rentals |
| Admin | 1 Rent a car for a customer sees every car and who has it

2 Sales report` - totals on screen and saves data/sales.json  

##### **USER BASED ACCESS**

Administrator username: admin   Password:123456

Customer Username: nauman Password: 123456
Customer username: joh Password:123456

We can use these users for testing our system.



3 Setup see below

Setup menu (for admin) : show settings, business name, currency,
max days per rental, long-rental discount, add a car, change a car price,
car in / out of service, remove a car.

## Car Rental rules

* Cars are rented by the day, starting today. A car is free again by itself
when the rental days are over.
* A car that is rented or out of service cannot be rented (clear error message).
* Max days and the long-rental discount come from the setup
(default: 30 days max, 10 % off from 7 days).
* A car cannot be removed while it is rented.
* Passwords have at least 6 characters.

## sales.json (admin)

Sales report:
json
  "rental\_id": 2,

&#x20;     "date": "2026-12-12",

&#x20;     "due\_date": "2026-12-22",

&#x20;     "car\_id": 3,

&#x20;     "car": "BMW X3",

&#x20;     "customer": "nauman ahmed",

&#x20;     "username": "nauman",

&#x20;     "days": 10,

&#x20;     "daily\_rate": 79.0,

&#x20;     "total": 711.0,

&#x20;     "rented\_by": "nauman",

&#x20;     "status": "Active"}



`rented\_by` details this shows whether the customer or the admin made the rental.



rental\_id,car\_id,car\_name,username,customer\_name,days,daily\_rate,total,start\_date,rented\_by

1,1,Toyota Yaris,joh,JOH,2,29.0,58.0,2026-12-10,joh

2,3,BMW X3,nauman,nauman ahmed,10,79.0,711.0,2026-12-12,nauman

3,2,VW Golf,nauman,nauman ahmed,6,39.0,234.0,2026-12-12,admin



## Structure

main.py                # menus and user input
car.py             # Car menu
rental.py          # Rental menu
user.py            # User menu
accounts.py        # Accounts menu
settings.py        # Settings menu
shop.py            # RentalShop
sales.py           # SalesReport
storage.py         # FileHandler
data/                  # cars.csv, rentals.csv, users.csv, settings.json, sales.json
tests/                 # 21 unit tests
Run the tests: `python -m unittest discover -s tests -t .`





If you Forgot the admin password Kindly Delete `data/users.csv` and start again.
To Reset the business: delete the files in `data/`

