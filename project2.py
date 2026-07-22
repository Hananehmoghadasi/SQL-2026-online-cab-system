from project1 import Taxi_online
from sqlite3 import IntegrityError
import logging
import traceback

tx = Taxi_online()


def main():
    while True:
        print('--------main menu--------')
        print('1- insert')
        print('2- delete')
        print('3- update')
        print('4- show')
        print('5- search')
        print('6- extra method(location and trips)')
        print('7- extra method(money)')
        print('8- exit')
        try:
            option = int(input('enter 1...7:'))
        except ValueError:
            print('error! please enter a number.')
            continue
        if option == 1:
            insert_menu()
        elif option == 2:
            delete_menu()
        elif option == 3:
            update_menu()
        elif option == 4:
            show_menu()
        elif option == 5:
            search_menu()
        elif option == 6:
            extra_menu()
        elif option == 7:
            show_money()
        elif option == 8:
            print('finished')
            break
        else:
            print('error!')


def insert_menu():
    while True:
        print('--------Insert menu--------')
        print('1- insert_user')
        print('2- insert_driver')
        print('3- insert_passenger')
        print('4- insert_vehicle')
        print('5- insert_driver_location')
        print('6- insert_trip')
        print('7- insert_payment')
        print('8- insert_review')
        print('9-back to main menu')
        try:
            option = int(input('enter 1...9:'))
        except ValueError:
            print('error! please enter a number.')
            continue
        if option == 1:
            fullname = input('enter full name:')
            phone = input('enter phone:')
            if not phone.isdigit():
                print('phone must be number!')
            tx.insert_user(fullname, phone)
        elif option == 2:
            try:
                user_id = int(input('enter user Id:'))
                rating = input('enter rating 0-5:')
                rating = float(rating) if rating else 0.0
                status = input('enter status between(active,inactive):')
                status = status if status else 'inactive'
                tx.insert_driver(user_id, rating, status)
            except IntegrityError:
                print('Error!')
                error_details = traceback.format_exc()
                logging.error(f'error:{error_details}')
        elif option == 3:
            try:
                user_id = int(input('enter user Id:'))
                credit = input('enter credit amount enter for 0:')
                credit = float(credit) if credit else 0.0
                lat = input('current latitude enter for skip:')
                long = input('current longitude enter for skip:')
                lat = float(lat) if lat else None
                long = float(long) if long else None
                tx.insert_passenger(user_id, credit, lat, long)
            except IntegrityError:
                print('Error!')
                error_details = traceback.format_exc()
                logging.error(f'error:{error_details}')

        elif option == 4:
            try:
                driver_id = int(input('enter driver Id:'))
                color = input('enter vehicle color:')
                model = input('enter vehicle model:')
                plate = input('enter vehicle plate number:')
                tx.insert_vehicle(driver_id, model, color, plate)
            except IntegrityError:
                print('Error!')
                error_details = traceback.format_exc()
                logging.error(f'error:{error_details}')
        elif option == 5:
            try:
                driver_id = int(input('enter driver Id:'))
                lat = float(input('enter latitude :'))
                long = float(input('enter longitude :'))
                tx.insert_driver_location(driver_id, lat, long)
            except IntegrityError:
                print('Error!')
                error_details = traceback.format_exc()
                logging.error(f'error:{error_details}')
        elif option == 6:
            try:
                driver_id = int(input('enter driver Id:'))
                passenger_id = int(input('enter passenger Id:'))
                start_lat = input('enter start latitude :')
                start_long = input('enter start longitude :')
                end_lat = input('enter end latitude enter for skip:')
                end_long = input('enter end longitude enter for skip:')
                end_lat = float(end_lat) if end_lat else None
                end_long = float(end_long) if end_long else None
                tx.insert_trip(passenger_id, driver_id, start_lat,
                               start_long, end_lat, end_long)
            except IntegrityError:
                print('Error!')
                error_details = traceback.format_exc()
                logging.error(f'error:{error_details}')
        elif option == 7:
            try:
                trip_id = int(input('enter trip Id:'))
                amount = float(input('enter amount:'))
                method = input('enter method(cash,card):')
                status = input(
                    'enter status (pending/completed/failed) enter for pending:')
                status = status if status else 'pending'
                tx.insert_payment(trip_id, amount, method, status)
            except IntegrityError:
                print('Error!')
                error_details = traceback.format_exc()
                logging.error(f'error:{error_details}')
        elif option == 8:
            try:
                trip_id = int(input('enter trip Id:'))
                user_id = int(input('enter user Id:'))
                rating = int(input('enter rating:'))
                comment = input('enter comment:')
                tx.insert_review(trip_id, user_id, rating, comment)
            except IntegrityError:
                print('Error!')
                error_details = traceback.format_exc()
                logging.error(f'error:{error_details}')
        elif option == 9:
            break
        else:
            print('error!')


def delete_menu():
    while True:
        print('--------delete menu--------')
        print('1- delete_user')
        print('2- delete_driver')
        print('3- delete_passenger')
        print('4- delete_vehicle')
        print('5- delete_trip')
        print('6- delete_payment')
        print('7-back to main menu')
        try:
            option = int(input('enter 1...7:'))
        except ValueError:
            print('error! please enter a number.')
            continue
        if option == 1:
            user_id = int(input('enter user Id:'))
            tx.delete_user(user_id)
        elif option == 2:
            driver_id = int(input('enter driver Id:'))
            tx.delete_driver(driver_id)
        elif option == 3:
            passenger_id = int(input('enter passenger Id:'))
            tx.delete_passenger(passenger_id)
        elif option == 4:
            vehicle_id = int(input('enter vehicle Id:'))
            tx.delete_vehicle(vehicle_id)
        elif option == 5:
            trip_id = int(input('enter trip Id:'))
            tx.delete_trip(trip_id)
        elif option == 6:
            payment_id = int(input('enter payment Id:'))
            tx.delete_payment(payment_id)
        elif option == 7:
            break
        else:
            print('error!')


def update_menu():
    while True:
        print('--------update menu--------')
        print('1- update_user')
        print('2- update_driver_status')
        print('3- update_driver_rating')
        print('4- update_passenger_credit')
        print('5- update_passenger_location')
        print('6- update_vehicle')
        print('7- update_review')
        print('8- update_trip_end_location')
        print('9- update_trip_status')
        print('10- update_payment_status')
        print('11-back to main menu')
        try:
            option = int(input('enter 1...11:'))
        except ValueError:
            print('error! please enter a number.')
        if option == 1:
            user_id = int(input('enter user Id:'))
            fullname = input('enter new full name:')
            phone = input('enter new phone:')
            if not phone.isdigit():
                print('phone must be number!')
            tx.update_user(user_id, fullname, phone)
        elif option == 2:
            driver_id = int(input('enter driver Id:'))
            new_status = input(
                'enter new status between(active,inactive/busy):')
            tx.update_driver_status(driver_id, new_status)
        elif option == 3:
            driver_id = int(input('enter driver Id:'))
            new_rating = float(input('enter new rating (0-5):'))
            tx.update_driver_rating(driver_id, new_rating)
        elif option == 4:
            passenger_id = int(input('enter passenger Id:'))
            new_credit = float(input('enter new credit (0-5):'))
            tx.update_passenger_credit(passenger_id, new_credit)
        elif option == 5:
            passenger_id = int(input('enter passenger Id:'))
            lat = float(input('current latitude enter for skip:'))
            long = float(input('current longitude enter for skip:'))
            tx.update_passenger_location(passenger_id, lat, long)
        elif option == 6:
            vehicle_id = int(input('enter vehicle Id:'))
            color = input('enter new vehicle color enter for skip:')
            model = input('enter new vehicle model enter for skip:')
            plate = input('enter new vehicle plate number enter for skip:')
            tx.update_vehicle(vehicle_id, model, color, plate)
        elif option == 7:
            review_id = int(input('enter review Id:'))
            rating = input('enter new rating(1-5) enter for skip:')
            rating = int(rating) if rating else None
            comment = input('enter new comment:')
            tx.update_review(review_id, rating, comment)
        elif option == 8:
            trip_id = int(input('enter trip Id:'))
            end_lat = float(input('enter end latitude:'))
            end_long = float(input('enter end longitude:'))
            tx.update_trip_end_location(trip_id, end_lat, end_long)
        elif option == 9:
            trip_id = int(input('enter trip Id:'))
            new_status = input(
                'enter new status(requested,accepted,started,completed,cancelled):')
            tx.update_trip_status(trip_id, new_status)
        elif option == 10:
            payment_id = int(input('enter payment Id:'))
            new_status = input('enter new status(pending,completed,failed):')
            tx.update_payment_status(payment_id, new_status)
        elif option == 11:
            break
        else:
            print('error!')


def show_menu():
    while True:
        print('--------show menu--------')
        print('1- show_user')
        print('2- show_driver')
        print('3- show_passenger')
        print('4- show_vehicle')
        print('5- show_trip')
        print('6- show_payment')
        print('7- show_review')
        print('8- show_available_drivers')
        print('9- show_trips_by_passenger')
        print('10- show_trips_by_driver')
        print('11- back to main menu')
        try:
            option = int(input('enter 1...11:'))
        except ValueError:
            print('error! please enter a number.')
            continue
        if option == 1:
            rs = tx.show_users()
            if rs:
                for r in rs:
                    print(r)
            else:
                print('no user found!')
        elif option == 2:
            rs = tx.show_drivers()
            if rs:
                for r in rs:
                    print(r)
            else:
                print('no driver found!')
        elif option == 3:
            rs = tx.show_passengers()
            if rs:
                for r in rs:
                    print(r)
            else:
                print('no passengers found!')
        elif option == 4:
            rs = tx.show_vehicles()
            if rs:
                for r in rs:
                    print(r)
            else:
                print('no vehicles found!')
        elif option == 5:
            rs = tx.show_trips()
            if rs:
                for r in rs:
                    print(r)
            else:
                print('no trips found!')
        elif option == 6:
            rs = tx.show_payments()
            if rs:
                for r in rs:
                    print(r)
            else:
                print('no payments found!')
        elif option == 7:
            rs = tx.show_reviews()
            if rs:
                for r in rs:
                    print(r)
            else:
                print('no reviews found!')
        elif option == 8:
            rs = tx.show_available_drivers()
            if rs:
                for r in rs:
                    print(r)
            else:
                print('no available_drivers found!')
        elif option == 9:
            passenger_id = int(input('enter passenger Id:'))
            rs = tx.show_trips_passenger(passenger_id)
            if rs:
                for r in rs:
                    print(r)
            else:
                print(f'no trips found for passenger:{passenger_id}!')
        elif option == 10:
            driver_id = int(input('enter driver Id:'))
            rs = tx.show_trips_driver(driver_id)
            if rs:
                for r in rs:
                    print(r)
            else:
                print(f'no trips found for driver:{driver_id}!')
        elif option == 11:
            break
        else:
            print('error!')


def search_menu():
    while True:
        print('--------search menu--------')
        print('1- search_user')
        print('2- search_driver')
        print('3- search_user_by_phone')
        print('4- search_passenger')
        print('5- search_vehicle')
        print('6- search_vehicle_by_plate')
        print('7- search_trip')
        print('8- search_payment')
        print('9- search_review')
        print('10- search_driver_last_location')
        print('11- back to main menu')
        try:
            option = int(input('enter 1...11:'))
        except ValueError:
            print('error! please enter a number.')
            continue
        if option == 1:
            user_id = int(input('enter user_id:'))
            x = tx.search_user(user_id)
            if x:
                print(x)
            else:
                print(f'there is no user found with id={user_id}')
        elif option == 2:
            driver_id = int(input('enter driver_id:'))
            x = tx.search_driver(driver_id)
            if x:
                print(x)
            else:
                print(f'there is no driver found with id={driver_id}')
        elif option == 3:
            phone = input('enter user phone:')
            if not phone.isdigit():
                print('phone must be number!')
            x = tx.search_user_by_phone(phone)
            if x:
                print(x)
            else:
                print(f'there is no user found with phone number={phone}')
        elif option == 4:
            passenger_id = int(input('enter passenger_id:'))
            x = tx.search_passenger(passenger_id)
            if x:
                print(x)
            else:
                print(f'there is no passenger found with id={passenger_id}')
        elif option == 5:
            vehicle_id = int(input('enter vehicle_id:'))
            x = tx.search_vehicle(vehicle_id)
            if x:
                print(x)
            else:
                print(f'there is no vehicle found with id={vehicle_id}')
        elif option == 6:
            plate = input('enter vehicle plate:')
            x = tx.search_vehicle_by_plate(plate)
            if x:
                print(x)
            else:
                print(f'there is no vehicle found with plate number={plate}')
        elif option == 7:
            trip_id = int(input('enter trip_id:'))
            x = tx.search_trip(trip_id)
            if x:
                print(x)
            else:
                print(f'there is no trip found with id={trip_id}')
        elif option == 8:
            payment_id = int(input('enter payment_id:'))
            x = tx.search_payment(payment_id)
            if x:
                print(x)
            else:
                print(f'there is no payment found with id={payment_id}')
        elif option == 9:
            review_id = int(input('enter review_id:'))
            x = tx.search_review(review_id)
            if x:
                print(x)
            else:
                print(f'there is no review found with id={review_id}')
        elif option == 10:
            driver_id = int(input('enter driver_id:'))
            x = tx.search_driver_location(driver_id)
            if x:
                print(x)
            else:
                print(
                    f'there is no location found for driver with id={driver_id}')
        elif option == 11:
            break
        else:
            print('error!')


def extra_menu():
    while True:
        print('--------extra menu--------')
        print('1- find_nearby_drivers')
        print('2- request_trip(select driver by system)')
        print('3- completed_trip(give end location to system)')
        print('4- calculate_distance between two points(driver and passenger)')
        print('5- back to main menu')
        try:
            option = int(input('enter 1...5:'))
        except ValueError:
            print('error! please enter a number.')
        if option == 1:
            lat = float(input('enter your latitude:'))
            long = float(input('enter your longitude:'))
            radius = input('enter radius in km(enter for 5 km):')
            radius = float(radius) if radius else 5.0
            drivers = tx.find_nearby_drivers(lat, long, radius)
            if drivers:
                print(f'found {len(drivers)} nearby drivers.')
            else:
                print('no active drivers found nearby!')

        elif option == 2:
            passenger_id = int(input('enter passenger Id:'))
            start_lat = float(input('enter start latitude:'))
            start_long = float(input('enter start longitude:'))
            have_distance = input('do you have destination?(y or n):')
            if have_distance == 'y':  # شماره مقصد رو میدونه یا نه
                end_lat = float(input('enter end latitude:'))
                end_long = float(input('enter end longitude:'))
                trip = tx.request_trip(
                    passenger_id, start_lat, start_long, end_lat, end_long)
            else:
                trip = tx.request_trip(passenger_id, start_lat, start_long)
            if trip:
                print(
                    f'trip {trip} created successfully! driver is on the way. ')

        elif option == 3:
            trip_id = int(input('enter trip Id:'))
            end_lat = float(input('enter end latitude:'))
            end_long = float(input('enter end longitude:'))
            tx.complete_trip(trip_id, end_lat, end_long)
        elif option == 4:
            lat1 = float(input('enter first latitude:'))
            long1 = float(input('enter first longitude:'))
            lat2 = float(input('enter second latitude:'))
            long2 = float(input('enter second longitude:'))
            distance = tx.calculate_distance(lat1, long1, lat2, long2)
            if distance:
                print(f'distance:{distance} km.')
        elif option == 5:
            break
        else:
            print('error!')


def show_money():
    while True:
        print('----------show money--------------')
        print('1- totall money from all trip')
        print('2- totall money for one driver')
        print('3- back to main menu')
        try:
            option = int(input('enter 1...5:'))
        except ValueError:
            print('error! please enter a number.')
            continue
        if option == 1:
            tx.cursor.execute(
                "select sum(price) from trips where status='completed'")
            total = tx.cursor.fetchone()[0]
            print(f'total money:{total} toman.')
        elif option == 2:
            driver_id = int(input('enter driver id:'))
            tx.cursor.execute(
                "select sum(price) from trips where driver_id=? and status='completed'", (driver_id,))
            total = tx.cursor.fetchone()[0]
            print(f'total money:{total} for driver:{driver_id} toman.')
        elif option == 3:
            break


if __name__ == "__main__":
    main()
