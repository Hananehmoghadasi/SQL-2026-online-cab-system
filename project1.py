from geopy.distance import geodesic
import sqlite3
import logging
import geopy
print("geopy imported successfully")


logging.basicConfig(
    level=logging.DEBUG,
    filename='db2.log',
    format='%(message)s - %(filename)s - %(asctime)s - %(levelname)s'
)


class Taxi_online:
    def __init__(self, db='taxi.db'):
        self.conn = sqlite3.connect(db)
        self.cursor = self.conn.cursor()
        self.cursor.execute('pragma foreign_keys=on;')
        self.create_tables()

    def create_tables(self):
        self.cursor.execute('''
                            create table if not exists users(
                                Id integer primary key autoincrement,
                                fullname text not null,
                                phone text not null unique, 
                                created_date timestamp default current_timestamp
                            )
                            ''')
        self.cursor.execute('''
                            create table if not exists drivers(
                                Id integer primary key autoincrement,
                                user_id integer not null,
                                rating real default 0.0,
                                status text default 'inactive', 
                                foreign key (user_id) references users(Id) on delete cascade,
                                unique(user_id)
                            )
                            ''')
        self.cursor.execute('''
                            create table if not exists passengers(
                                Id integer primary key autoincrement,
                                user_id integer not null,
                                credit real default 0.0,
                                current_lat real, 
                                current_long real, 
                                foreign key (user_id) references users(Id) on delete cascade,
                                unique(user_id)
                            )
                            ''')
        self.cursor.execute('''
                            create table if not exists vehicles(
                                Id integer primary key autoincrement,
                                driver_id integer not null,
                                model text not null,
                                color text not null, 
                                plate text not null, 
                                foreign key (driver_id) references drivers(Id) on delete cascade,
                                unique(driver_id)
                            )
                            ''')
        self.cursor.execute('''
                            create table if not exists driver_location(
                                Id integer primary key autoincrement,
                                driver_id integer not null,
                                latitude real not null, 
                                longitude real not null, 
                                lastupdate timestamp default current_timestamp, 
                                foreign key (driver_id) references drivers(Id) on delete cascade
                            )
                            ''')
        self.cursor.execute('''
                            create table if not exists trips(
                                Id integer primary key autoincrement,
                                driver_id integer not null,
                                passenger_id integer not null,
                                start_lat real not null, 
                                start_long real not null, 
                                end_lat real, 
                                end_long real, 
                                status text default 'requested',
                                price real default 0.0,
                                created_date timestamp default current_timestamp, 
                                foreign key (driver_id) references drivers(Id) on delete cascade,
                                foreign key (passenger_id) references passengers(Id) on delete cascade
                            )
                            ''')
        self.cursor.execute('''
                                create table if not exists payments(
                                    Id integer primary key autoincrement,
                                    trip_id integer not null,
                                    amount real not null, 
                                    method text not null, 
                                    status text default 'pending', 
                                    foreign key (trip_id) references trips(Id) on delete cascade
                                )
                                ''')
        self.cursor.execute('''
                                create table if not exists Reviews(
                                    Id integer primary key autoincrement,
                                    trip_id integer not null,
                                    user_id integer not null,
                                    rating integer check(rating>=1 and rating<=5), 
                                    comment text, 
                                    foreign key (trip_id) references trips(Id) on delete cascade,
                                    foreign key (user_id) references users(Id) on delete cascade
                                )
                                ''')
# --------------------------insert------------------------

    def insert_user(self, fullname, phone):
        try:
            sql = 'insert into users(fullname,phone) values(?,?)'
            val = (fullname, phone)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print('user saved successfully.')
            logging.info(
                f'user record with full name:{fullname} and phone number:{phone} saved.')
        except sqlite3.IntegrityError:
            print('youre phone number already exists!')

    def insert_driver(self, user_id, rating=0.0, status='inactive'):
        user = self.search_user(user_id)
        if user:
            try:
                sql = 'insert into drivers(user_id,rating,status) values(?,?,?)'
                val = (user_id, rating, status)
                self.cursor.execute(sql, val)
                self.conn.commit()
                print('driver saved successfully.')
                logging.info(f'driver record with user id:{user_id}saved.')
            except sqlite3.IntegrityError:
                print(f'this user:{user_id} is alraedy a driver!')
        else:
            print(f'user with id:{user_id} doesnt exists!')

    def insert_passenger(self, user_id, credit=0.0, current_lat=None, current_long=None):
        user = self.search_user(user_id)
        if user:
            try:
                sql = 'insert into passengers(user_id, credit, current_lat, current_long) values(?,?,?,?)'
                val = (user_id, credit, current_lat, current_long)
                self.cursor.execute(sql, val)
                self.conn.commit()
                print('passenger saved successfully.')
                logging.info(f'passenger record with user id:{user_id}saved.')
            except sqlite3.IntegrityError:
                print(f'this user:{user_id} is alraedy a passenger!')
        else:
            print(f'user with id:{user_id} doesnt exists!')

    def insert_vehicle(self, driver_id, model, color, plate):
        driver = self.search_driver(driver_id)
        if driver:
            try:
                sql = 'insert into vehicles(driver_id, model, color, plate) values(?,?,?,?)'
                val = (driver_id, model, color, plate)
                self.cursor.execute(sql, val)
                self.conn.commit()
                print('vehicle saved successfully.')
                logging.info(
                    f'vehicle record with dvriver id:{driver_id}saved.')
            except sqlite3.IntegrityError:
                print(f'this plate:{plate} is alraedy exists!')
        else:
            print(f'driver with id:{driver_id} doesnt exists!')

    def insert_driver_location(self, driver_id, latitude, longitude):
        driver = self.search_driver(driver_id)
        if driver:
            sql = 'insert into driver_location(driver_id, latitude, longitude) values(?,?,?)'
            val = (driver_id, latitude, longitude)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print('driver location updated successfully.')
            logging.info(
                f'driver:{driver_id} location updated successfully.')
        else:
            print(f'driver with id:{driver_id} doesnt exists!')

    def insert_trip(self, passenger_id, driver_id, start_lat, start_long, end_lat=None, end_long=None):
        passenger = self.search_passenger(passenger_id)
        driver = self.search_driver(driver_id)
        if not passenger:
            print(f'passenger with id:{passenger_id} doesnt exists!')
        if not driver:
            print(f'driver with id:{driver_id} doesnt exists!')
        self.update_passenger_location(passenger_id, start_lat, start_long)
        sql = 'insert into trips(passenger_id, driver_id, start_lat, start_long, end_lat, end_long) values(?,?,?,?,?,?)'
        val = (passenger_id, driver_id, start_lat,
               start_long, end_lat, end_long)
        self.cursor.execute(sql, val)
        self.conn.commit()
        print('trip created successfully.')
        logging.info(
            f'trip for passenger:{passenger_id} with driver{driver_id} saved.')

    def insert_payment(self, trip_id, amount, method, status='pending'):
        trip = self.search_trip(trip_id)
        if not trip:
            print(f'trip with id:{trip_id} doesnt exists!')
        sql = 'insert into payments(trip_id, amount, method, status) values(?,?,?,?)'
        val = (trip_id, amount, method, status)
        self.cursor.execute(sql, val)
        self.conn.commit()
        print(f'payment of {amount} for trip{trip_id}')
        logging.info(
            f'payment of {amount} for trip{trip_id} saved.')

    def insert_review(self, trip_id, user_id, rating, comment=''):
        trip = self.search_trip(trip_id)
        user = self.search_user(user_id)
        if not trip:
            print(f'trip with id:{trip_id} doesnt exists!')
        if not user:
            print(f'user with id:{user_id} doesnt exists!')
        sql = 'insert into reviews(trip_id, user_id, rating, comment) values(?,?,?,?)'
        val = (trip_id, user_id, rating, comment)
        self.cursor.execute(sql, val)
        self.conn.commit()
        print(f'review saved for trip{trip_id}')
        logging.info(
            f'review saved for trip{trip_id}')
# --------------------------delete------------------------

    def delete_user(self, user_id):
        user = self.search_user(user_id)
        if user:
            sql = 'delete from users where Id=?'
            val = (user_id,)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(f'user with id:{user_id} deleted.')
            logging.critical(f'user with id:{user_id} deleted.')
        else:
            print(f'no user found with id:{user_id}')

    def delete_driver(self, driver_id):
        driver = self.search_driver(driver_id)
        if driver:
            sql = 'delete from drivers where Id=?'
            val = (driver_id,)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(f'driver with id:{driver_id} deleted.')
            logging.critical(f'driver with id:{driver_id} deleted.')
        else:
            print(f'no driver found with id:{driver_id}')

    def delete_passenger(self, passenger_id):
        passenger = self.search_passenger(passenger_id)
        if passenger:
            sql = 'delete from passengers where Id=?'
            val = (passenger_id,)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(f'passenger with id:{passenger_id} deleted.')
            logging.critical(f'passenger with id:{passenger_id} deleted.')
        else:
            print(f'no passenger found with id:{passenger_id}')

    def delete_vehicle(self, vehicle_id):
        vehicle = self.search_vehicle(vehicle_id)
        if vehicle:
            sql = 'delete from vehicles where Id=?'
            val = (vehicle_id,)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(f'vehicle with id:{vehicle_id} deleted.')
            logging.critical(f'vehicle with id:{vehicle_id} deleted.')
        else:
            print(f'no vehicle found with id:{vehicle_id}')

    def delete_trip(self, trip_id):
        trip = self.search_trip(trip_id)
        if trip:
            sql = 'delete from trips where Id=?'
            val = (trip_id,)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(f'trip with id:{trip_id} deleted.')
            logging.critical(f'trip with id:{trip_id} deleted.')
        else:
            print(f'no trip found with id:{trip_id}')

    def delete_payment(self, payment_id):
        payment = self.search_payment(payment_id)
        if payment:
            sql = 'delete from payments where Id=?'
            val = (payment_id,)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(f'payment with id:{payment_id} deleted.')
            logging.critical(f'payment with id:{payment_id} deleted.')
        else:
            print(f'no payment found with id:{payment_id}')
# --------------------------update------------------------

    def update_user(self, user_id, new_fullname, new_phone):
        if new_fullname:
            sql = 'update users set fullname=? where Id=?'
            val = (new_fullname, user_id)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(
                f'user {user_id} with new fullname{new_fullname} updated successfully.')
            logging.info(
                f'user {user_id} with new fullname{new_fullname} updated successfully.')
        if new_phone:
            try:
                sql = 'update users set phone=? where Id=?'
                val = (new_phone, user_id)
                self.cursor.execute(sql, val)
                self.conn.commit()
                print(
                    f'user {user_id} with new phone{new_phone} updated successfully.')
                logging.info(
                    f'user {user_id} with new phone{new_phone} updated successfully.')
            except sqlite3.IntegrityError:
                print('youre phone number already exists!')

    def update_driver_status(self, driver_id, new_status):
        driver = self.search_driver(driver_id)
        if driver:
            sql = 'update drivers set status=? where Id=?'
            val = (new_status, driver_id)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(
                f'driver {driver_id} with new status{new_status} updated successfully.')
            logging.info(
                f'driver {driver_id} with new status{new_status} updated successfully.')
        else:
            print(f'no driver found with id:{driver_id}')

    def update_driver_rating(self, driver_id, new_rating):
        driver = self.search_driver(driver_id)
        if driver:
            sql = 'update drivers set rating=? where Id=?'
            val = (new_rating, driver_id)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(
                f'driver {driver_id} with new rating{new_rating} updated successfully.')
            logging.info(
                f'driver {driver_id} with new rating{new_rating} updated successfully.')
        else:
            print(f'no driver found with id:{driver_id}')

    def update_passenger_credit(self, passenger_id, new_credit):
        passenger = self.search_passenger(passenger_id)
        if passenger:
            sql = 'update passengers set credit=? where Id=?'
            val = (new_credit, passenger_id)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(
                f'passenger {passenger_id} with new credit{new_credit} updated successfully.')
            logging.info(
                f'passenger {passenger_id} with new credit{new_credit} updated successfully.')
        else:
            print(f'no passenger found with id:{passenger_id}')

    def update_passenger_location(self, passenger_id, new_current_lat, new_current_long):
        passenger = self.search_passenger(passenger_id)
        if passenger:
            sql = 'update passengers set current_lat=? ,current_long=? where Id=?'
            val = (new_current_lat, new_current_long, passenger_id)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(
                f'passenger {passenger_id} with new location{new_current_lat},{new_current_long} updated successfully.')
            logging.info(
                f'passenger {passenger_id} with new location{new_current_lat},{new_current_long} updated successfully.')
        else:
            print(f'no passenger found with id:{passenger_id}')

    def update_vehicle(self, vehicle_id, new_model, new_color, new_plate):
        vehicle = self.search_vehicle(vehicle_id)
        if not vehicle:
            print(f'No vehicle found with id {vehicle_id}')
            return
        if new_model:
            sql = 'update vehicles set model=? where Id=?'
            val = (new_model, vehicle_id)
            self.cursor.execute(sql, val)
        if new_color:
            sql = 'update vehicles set color=? where Id=?'
            val = (new_color, vehicle_id)
            self.cursor.execute(sql, val)
        if new_plate:
            try:
                sql = 'update vehicles set plate=? where Id=?'
                val = (new_plate, vehicle_id)
                self.cursor.execute(sql, val)
            except sqlite3.IntegrityError:
                print(f'this plate {new_plate} already exists!')
        self.conn.commit()
        print(f'Vehicle with id:{vehicle_id} updated.')

    def update_review(self, review_id, new_rating, new_comment):
        review = self.search_review(review_id)
        if not review:
            print(f'No review found with id {review_id}')
        if new_rating:
            sql = 'update reviews set rating=? where Id=?'
            val = (new_rating, review_id)
            self.cursor.execute(sql, val)
        if new_comment:
            sql = 'update reviews set comment=? where Id=?'
            val = (new_comment, review_id)
            self.cursor.execute(sql, val)
        self.conn.commit()
        print(f'review with id:{review_id} updated.')

    def update_trip_end_location(self, trip_id, new_end_lat, new_end_long):
        trip = self.search_trip(trip_id)
        if trip:
            sql = 'update trips set end_lat=? , end_long=? where Id=?'
            val = (new_end_lat, new_end_long, trip_id)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(
                f'trip {trip_id} with new new end location{new_end_lat},{new_end_long} updated successfully.')
            logging.info(
                f'trip {trip_id} with new new end location{new_end_lat},{new_end_long} updated successfully.')
        else:
            print(f'no trip found with id:{trip_id}')

    def update_trip_status(self, trip_id, new_status):
        trip = self.search_trip(trip_id)
        if trip:
            sql = 'updated trips set status=? where Id=?'
            val = (new_status, trip_id)
            self.cursor.execute(sql, val)
            self.conn.commit()
            print(
                f'trip with id:{trip_id} and new status:{new_status} updated successfully.')
            logging.info(
                f'trip with id:{trip_id} and new status:{new_status} updated successfully.')
        else:
            print(f'no trip found with id:{trip_id}')

    def update_payment_status(self, payment_id, new_status):
        sql = 'update payments set status=? where Id=?'
        val = (new_status, payment_id)
        self.cursor.execute(sql, val)
        self.conn.commit()
        print(
            f'payment with id:{payment_id} and new status:{new_status} updated successfully')
        logging.info(
            f'payment with id:{payment_id} and new status:{new_status} updated successfully')
# --------------------------search------------------------

    def search_user(self, user_id):
        sql = 'select * from users where Id=?'
        val = (user_id,)
        user = self.cursor.execute(sql, val).fetchone()
        return user

    def search_user_by_phone(self, phone):
        sql = 'select * from users where phone=?'
        val = (phone,)
        user = self.cursor.execute(sql, val).fetchone()
        return user

    def search_driver(self, driver_id):
        sql = 'select * from drivers where Id=?'
        val = (driver_id,)
        driver = self.cursor.execute(sql, val).fetchone()
        return driver

    def search_passenger(self, passenger_id):
        sql = 'select * from passengers where Id=?'
        val = (passenger_id,)
        passenger = self.cursor.execute(sql, val).fetchone()
        return passenger

    def search_vehicle(self, vehicle_id):
        sql = 'select * from vehicles where Id=?'
        val = (vehicle_id,)
        vehicle = self.cursor.execute(sql, val).fetchone()
        return vehicle

    def search_vehicle_by_plate(self, plate):
        sql = 'select * from vehicles where plate=?'
        val = (plate,)
        vehicle = self.cursor.execute(sql, val).fetchone()
        return vehicle

    def search_trip(self, trip_id):
        sql = 'select * from trips where Id=?'
        val = (trip_id,)
        trip = self.cursor.execute(sql, val).fetchone()
        return trip

    def search_payment(self, payment_id):
        sql = 'select * from payments where Id=?'
        val = (payment_id,)
        payment = self.cursor.execute(sql, val).fetchone()
        return payment

    def search_review(self, review_id):
        sql = 'select * from reviews where Id=?'
        val = (review_id,)
        review = self.cursor.execute(sql, val).fetchone()
        return review

    def search_driver_location(self, driver_id):
        sql = 'select * from driver_location where driver_id=? order by lastupdate desc limit 1 '
        val = (driver_id,)
        driver_location = self.cursor.execute(sql, val).fetchone()
        return driver_location
# --------------------------show------------------------

    def show_users(self):
        sql = 'select * from users'
        x = self.cursor.execute(sql,).fetchall()
        return x

    def show_drivers(self):
        sql = '''
            select d.* , u.fullname , u.phone 
            from drivers d 
            join users u on d.user_id = u.Id
        '''
        x = self.cursor.execute(sql,).fetchall()
        return x

    def show_passengers(self):
        sql = '''
            select p.* , u.fullname , u.phone 
            from passengers p 
            join users u on p.user_id = u.Id
        '''
        x = self.cursor.execute(sql,).fetchall()
        return x

    def show_vehicles(self):
        sql = '''
            select v.* , d.user_id , u.fullname as driver_name
            from vehicles v 
            join drivers d on v.driver_id = d.Id
            join users u on d.user_id = u.Id
        '''
        x = self.cursor.execute(sql,).fetchall()
        return x

    def show_trips(self):
        sql = '''
            select t.* , p.user_id as passenger_user_id,
                        d.user_id  as driver_user_id
            from trips t 
            join passengers p on t.passenger_id = p.Id
            join drivers d on t.driver_id = d.Id
        '''
        x = self.cursor.execute(sql,).fetchall()
        return x

    def show_payments(self):
        sql = '''
            select p.* , t.status as trip_status
            from payments p 
            join trips t on p.trip_id = t.Id
        '''
        x = self.cursor.execute(sql,).fetchall()
        return x

    def show_reviews(self):
        sql = '''
            select r.* , u.fullname as user_name
            from reviews r
            join users u on r.user_id = u.Id
        '''
        x = self.cursor.execute(sql,).fetchall()
        return x

    def show_available_drivers(self):
        sql = '''
            select d.* , u.fullname , u.phone , dl.latitude , dl.longitude
            from drivers d
            join users u on d.user_id = u.Id
            left join driver_location dl on d.id = dl.driver_id
            where d.status = 'active'
        '''
        x = self.cursor.execute(sql,).fetchall()
        return x

    def show_trips_passenger(self, passenger_id):
        sql = 'select * from trips where passenger_id = ?'
        val = (passenger_id,)
        x = self.cursor.execute(sql, val).fetchall()
        return x

    def show_trips_driver(self, driver_id):
        sql = 'select * from trips where driver_id = ?'
        val = (driver_id,)
        x = self.cursor.execute(sql, val).fetchall()
        return x
# ------------------extra-------------------------------------------

    def calculate_distance(self, lat1, long1, lat2, long2):
        point1 = (lat1, long1)
        point2 = (lat2, long2)
        # فاصله واقعی روی کره زمین رو محاسبه میکنه
        return geodesic(point1, point2).kilometers

    def find_nearby_drivers(self, passenger_lat, passenger_long, radius_km=5):
        nearby = []
        sql = "select * from drivers where status='active'"
        self.cursor.execute(sql)
        drivers = self.cursor.fetchall()
        for d in drivers:
            driver_id = d[0]
            sql = "select * from driver_location where driver_id = ? order by lastupdate desc limit 1"
            val = (driver_id,)
            self.cursor.execute(sql, val)
            loc = self.cursor.fetchone()
            if loc:
                dr_lat = loc[2]
                dr_long = loc[3]
                dist = self.calculate_distance(
                    passenger_lat, passenger_long, dr_lat, dr_long)
                if dist <= radius_km:
                    nearby.append((driver_id, d[2], dist))
        return nearby  # لیست راننده های نزدیک رو برمیگردونه

    def request_trip(self, passenger_id, start_lat, start_long, end_lat=None, end_long=None):
        sql = "update passengers set current_lat =? , current_long=? where Id=?"
        val = (start_lat, start_long, passenger_id)
        self.cursor.execute(sql, val)
        self.conn.commit()

        drivers = self.find_nearby_drivers(start_lat, start_long, 5)
        if not drivers:
            print("i cant find active driver near you.")
            return None

        best_driver = drivers[0]
        driver_id = best_driver[0]
        estimated_price = 0
        if end_lat and end_long:
            distance = self.calculate_distance(
                start_lat, start_long, end_lat, end_long)
            estimated_price = self.calculate_price(distance)
            print(f'estimated distance:{distance}')
            print(f'estimated price:{estimated_price}')
        # یک سفر جدید تو تریپ ذخیره میکنه
        sql = '''
            insert into trips(passenger_id, driver_id, start_lat, start_long, end_lat,end_long,status,price)
            values(?,?,?,?,?,?,'requested',?)
            '''
        val = (passenger_id, driver_id, start_lat,
               start_long, end_lat, end_long, estimated_price)
        self.cursor.execute(sql, val)
        self.conn.commit()
        trip_id = self.cursor.lastrowid

        self.cursor.execute(
            "update drivers set status='busy' where Id = ?", (driver_id,))
        self.conn.commit()

        print(f'trip with id :{trip_id} and with driver:{driver_id} saved.')
        return trip_id

    def complete_trip(self, trip_id, end_lat, end_long):
        self.cursor.execute(
            'select * from trips where Id=?', (trip_id,))
        trip = self.cursor.fetchone()
        if not trip:
            print('trip doesnt found')
            return
        driver_id = trip[1]
        start_lat = trip[3]
        start_long = trip[4]
        distance = self.calculate_distance(
            start_lat, start_long, end_lat, end_long)
        final_price = self.calculate_price(distance)
        self.cursor.execute(
            "update trips set end_lat=?,end_long=?,status='completed',price=? where Id=?", (end_lat, end_long, final_price, trip_id))
        self.conn.commit()
        self.cursor.execute(
            "update drivers set status= 'active' where Id = ?", (driver_id,))
        self.conn.commit()
        print(f'trip with id:{trip_id} finished successfully.')
        print(f'final distance in this trip:{distance}')
        print(f'final price in this trip:{final_price}')

    def calculate_price(self, distance_km):
        rate_per_km = 10000
        min_price = 20000
        price = distance_km*rate_per_km
        if price < min_price:
            price = min_price
        return int(price)
