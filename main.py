import sys
import csv
import os

class InvalidTime(Exception):
    pass

class TimeslotAlreadyBookedError(Exception):
    pass

class RoomNotFoundError(Exception):
    pass

class RoomAlreadyExisitsError(Exception):
    pass

class Room:
    def __init__(self, room_no: str, building: str, capacity: int, booked_time=None):
        self.room_no = room_no
        self.building = building
        self.capacity = capacity
        self.booked_hours = set(booked_time or [])
    
    def book(self, time: int):
        if time<0 or time>23 :
            raise InvalidTime("Hour must be between 0 and 23")
        if time in self.booked_hours :
            raise TimeslotAlreadyBookedError(f"Room {self.room_no} is already booked at that hour")
        self.booked_hours.add(time)
    
    def isFree(self, time: int) -> bool:
        return time not in self.booked_hours
    
    def __str__(self):
        booked_hrs = ",".join(map(str, sorted(self.booked_hours))) or "No Booking"
        return f" Room: {self.room_no} \n Building: {self.building} \n Capacity: {self.capacity} \n Booking: {booked_hrs}"

class services:
    CSV_FILE = "bookings_final_state.csv"
    def __init__(self):
        self.rooms = {}
        self.loadFromCSV() 
    def createRoom(self, room_no: str, building: str, capacity: int):
        if room_no in self.rooms:
            raise RoomAlreadyExisitsError(f"Room {room_no} Already exists")
        self.rooms[room_no] = Room(room_no, building, capacity)
        print(f"Room {room_no} created successfully.")

    def bookRoom(self, room_no: str, time: int):
        room = self.rooms.get(room_no)
        if not room:
            raise RoomNotFoundError(f"Room {room_no} not found")
        room.book(time)
        print(f"Room {room_no} successfully booked for hour {time}.")

    def viewRoom(self, room_no: str):
        room = self.rooms.get(room_no)
        if not room:
            raise RoomNotFoundError(f"Room {room_no} not found")
        print("---Room Details---")
        print(room)

    def findRooms(self, building=None, minCapacity=None, isFreeHour=None):
        results = list(self.rooms.values())
        if building:
            for r in results:
                if r.building.lower()!=building.lower():
                    results.remove(r)
        if minCapacity:
            for r in results:
                if r.capacity > minCapacity:
                    results.remove(r)
        if isFreeHour is not None:
            for r in results:
                if not r.isFree(isFreeHour):
                    results.remove(r)
        if not results:
            print("No rooms match your criteria.")
        else:
            print(f"\n Found {len(results)} rooms: ")
            for r in results:
                print("---Room Details---")
                print(r)
    
    def saveToCSV(self):
        with open(self.CSV_FILE, "w") as f:
            writer = csv.writer(f)
            writer.writerow(["room_no", "building", "capacity", "booked_times"])
            for room in self.rooms.values():
                booked_time = ";".join(map(str, sorted(room.booked_hours)))
                writer.writerow([room.room_no, room.building, room.capacity, booked_time])
        print(f"Saved data to {self.CSV_FILE}")

    def loadFromCSV(self):
        if not os.path.exists(self.CSV_FILE):
            return
        with open(self.CSV_FILE, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                booked_time = (
                    [int(hour) for hour in row["booked_times"].split(";")]
                    if row["booked_times"]
                    else []
                )
                self.rooms[row["room_no"]] = Room(row["room_no"], row["building"], int(row["capacity"]), booked_time)
        print(f"Loaded from {self.CSV_FILE}")

def main():
    service = services()

    while True:
        print("\n===== ROOM BOOKING SYSTEM =====")
        print("1. Create a New Room")
        print("2. Book a Room")
        print("3. Filter / Find Rooms")
        print("4. View Room Details")
        print("5. Exit")

        choice = input("\nEnter your choice (1-5): ").strip()

        try:
            if choice == "1":
                print("----Create a New Room----")
                room_no = input("Enter Room No: ").strip()
                building = input("Enter Building Name: ").strip()
                capacity = int(input("Enter Capacity: ").strip())
                service.createRoom(room_no, building, capacity)

            elif choice == "2":
                print("----Book a Room----")
                room_no = input("Enter Room No: ").strip()
                hour = int(input("Enter hour (0–23): ").strip())
                service.bookRoom(room_no, hour)

            elif choice == "3":
                print("----Find a Room----")
                building = input("Filter by building (or leave blank): ").strip() or None
                cap = input("Minimum capacity (or leave blank): ").strip()
                min_capacity = int(cap) if cap else None
                hour_input = input("Free at hour (0–23, or leave blank): ").strip()
                isFreeHour = int(hour_input) if hour_input else None
                service.findRooms(building, min_capacity, isFreeHour)

            elif choice == "4":
                print("----View a Room's Schedule----")
                room_no = input("Enter Room No to view: ").strip()
                service.viewRoom(room_no)

            elif choice == "5":
                service.saveToCSV()
                print("Goodbye!!")
                sys.exit(0)

            else:
                print("Invalid choice, please select between 1–5.")

        except (RoomAlreadyExisitsError, RoomNotFoundError, 
                TimeslotAlreadyBookedError, InvalidTime , ValueError) as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()

