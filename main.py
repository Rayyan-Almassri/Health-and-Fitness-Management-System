"""
Health and Fitness Club Management System
Main CLI Application
"""
import sys
from datetime import datetime, date, time, timedelta
from tabulate import tabulate
from services import MemberService, TrainerService, AdminService

class FitnessClubCLI:
    """Command-line interface for the fitness club system"""
    
    def __init__(self):
        self.current_user = None
        self.current_role = None
    
    def clear_screen(self):
        """Clear the console screen"""
        print("\n" * 2)
    
    def print_header(self, title):
        """Print a formatted header"""
        print("\n" + "="*60)
        print(f"  {title}")
        print("="*60 + "\n")
    
    def print_result(self, result):
        """Print operation result"""
        if result.get('success'):
            print(f"✓ {result.get('message', 'Operation successful')}")
        else:
            print(f"✗ {result.get('message', 'Operation failed')}")
    
    def main_menu(self):
        """Display main menu"""
        while True:
            self.print_header("Health & Fitness Club Management System")
            print("1. Member Functions")
            print("2. Trainer Functions")
            print("3. Administrative Functions")
            print("4. Exit")
            
            choice = input("\nSelect role (1-4): ").strip()
            
            if choice == '1':
                self.member_menu()
            elif choice == '2':
                self.trainer_menu()
            elif choice == '3':
                self.admin_menu()
            elif choice == '4':
                print("\nThank you for using the Fitness Club Management System!")
                sys.exit(0)
            else:
                print("Invalid choice. Please try again.")
    
    def member_menu(self):
        """Member operations menu"""
        while True:
            self.print_header("Member Functions")
            print("1. Register New Member")
            print("2. Update Profile")
            print("3. Add Fitness Goal")
            print("4. Log Health Metric")
            print("5. View Health History")
            print("6. View Dashboard")
            print("7. Schedule Personal Training Session")
            print("8. Register for Group Class")
            print("9. Cancel Class Registration")
            print("0. Back to Main Menu")
            
            choice = input("\nSelect option (0-9): ").strip()
            
            if choice == '1':
                self.register_member()
            elif choice == '2':
                self.update_profile()
            elif choice == '3':
                self.add_fitness_goal()
            elif choice == '4':
                self.log_health_metric()
            elif choice == '5':
                self.view_health_history()
            elif choice == '6':
                self.view_dashboard()
            elif choice == '7':
                self.schedule_pt_session()
            elif choice == '8':
                self.register_for_class()
            elif choice == '9':
                self.cancel_class_registration()
            elif choice == '0':
                break
            else:
                print("Invalid choice.")
            
            input("\nPress Enter to continue...")
    
    def register_member(self):
        """Register a new member"""
        print("\n--- Register New Member ---")
        email = input("Email: ").strip()
        password = input("Password: ").strip()
        first_name = input("First Name: ").strip()
        last_name = input("Last Name: ").strip()
        
        dob_str = input("Date of Birth (YYYY-MM-DD, optional): ").strip()
        dob = datetime.strptime(dob_str, "%Y-%m-%d").date() if dob_str else None
        
        gender = input("Gender (optional): ").strip() or None
        phone = input("Phone (optional): ").strip() or None
        address = input("Address (optional): ").strip() or None
        
        result = MemberService.register_member(
            email, password, first_name, last_name, 
            dob, gender, phone, address
        )
        self.print_result(result)
        if result['success']:
            print(f"Member ID: {result['member_id']}")
    
    def update_profile(self):
        """Update member profile"""
        print("\n--- Update Profile ---")
        member_id = int(input("Member ID: ").strip())
        
        print("Leave blank to keep current value:")
        first_name = input("First Name: ").strip() or None
        last_name = input("Last Name: ").strip() or None
        phone = input("Phone: ").strip() or None
        address = input("Address: ").strip() or None
        
        updates = {}
        if first_name: updates['first_name'] = first_name
        if last_name: updates['last_name'] = last_name
        if phone: updates['phone'] = phone
        if address: updates['address'] = address
        
        result = MemberService.update_profile(member_id, **updates)
        self.print_result(result)
    
    def add_fitness_goal(self):
        """Add a fitness goal"""
        print("\n--- Add Fitness Goal ---")
        member_id = int(input("Member ID: ").strip())
        goal_type = input("Goal Type (e.g., Weight Loss, Muscle Gain): ").strip()
        target_value = float(input("Target Value: ").strip())
        current_value = input("Current Value (optional): ").strip()
        current_value = float(current_value) if current_value else None
        
        target_date_str = input("Target Date (YYYY-MM-DD, optional): ").strip()
        target_date = datetime.strptime(target_date_str, "%Y-%m-%d").date() if target_date_str else None
        
        result = MemberService.add_fitness_goal(
            member_id, goal_type, target_value, current_value, target_date
        )
        self.print_result(result)
    
    def log_health_metric(self):
        """Log health metrics"""
        print("\n--- Log Health Metric ---")
        member_id = int(input("Member ID: ").strip())
        
        weight = input("Weight (kg, optional): ").strip()
        height = input("Height (cm, optional): ").strip()
        body_fat = input("Body Fat % (optional): ").strip()
        heart_rate = input("Heart Rate (bpm, optional): ").strip()
        blood_pressure = input("Blood Pressure (optional): ").strip() or None
        notes = input("Notes (optional): ").strip() or None
        
        result = MemberService.log_health_metric(
            member_id,
            weight=float(weight) if weight else None,
            height=float(height) if height else None,
            body_fat_percentage=float(body_fat) if body_fat else None,
            heart_rate=int(heart_rate) if heart_rate else None,
            blood_pressure=blood_pressure,
            notes=notes
        )
        self.print_result(result)
    
    def view_health_history(self):
        """View health history"""
        print("\n--- Health History ---")
        member_id = int(input("Member ID: ").strip())
        
        result = MemberService.get_health_history(member_id)
        if result['success']:
            metrics = result['metrics']
            if metrics:
                table = []
                for m in metrics:
                    table.append([
                        m['recorded_date'],
                        m['weight'],
                        m['height'],
                        m['body_fat_percentage'],
                        m['heart_rate'],
                        m['blood_pressure']
                    ])
                print(tabulate(table, headers=[
                    'Date', 'Weight', 'Height', 'Body Fat %', 'Heart Rate', 'BP'
                ], tablefmt='grid'))
            else:
                print("No health metrics recorded.")
        else:
            self.print_result(result)
    
    def view_dashboard(self):
        """View member dashboard"""
        print("\n--- Member Dashboard ---")
        member_id = int(input("Member ID: ").strip())
        
        result = MemberService.get_dashboard(member_id)
        if result['success']:
            print(f"\nMember: {result['member_info']['name']}")
            print(f"Email: {result['member_info']['email']}")
            print(f"Status: {result['member_info']['membership_status']}")
            
            print("\n--- Latest Metrics ---")
            metrics = result['latest_metrics']
            print(f"Weight: {metrics['weight']} kg" if metrics['weight'] else "Weight: Not recorded")
            print(f"Heart Rate: {metrics['heart_rate']} bpm" if metrics['heart_rate'] else "Heart Rate: Not recorded")
            
            print(f"\n--- Active Goals ({result['active_goals_count']}) ---")
            for goal in result['active_goals']:
                print(f"- {goal['goal_type']}: {goal['current_value']} → {goal['target_value']}")
            
            print(f"\n--- Stats ---")
            print(f"Total Classes: {result['total_classes']}")
            print(f"Upcoming PT Sessions: {len(result['upcoming_sessions'])}")
        else:
            self.print_result(result)
    
    def schedule_pt_session(self):
        """Schedule personal training session"""
        print("\n--- Schedule PT Session ---")
        member_id = int(input("Member ID: ").strip())
        trainer_id = int(input("Trainer ID: ").strip())
        
        date_str = input("Session Date (YYYY-MM-DD): ").strip()
        session_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        
        start_str = input("Start Time (HH:MM): ").strip()
        start_time = datetime.strptime(start_str, "%H:%M").time()
        
        end_str = input("End Time (HH:MM): ").strip()
        end_time = datetime.strptime(end_str, "%H:%M").time()
        
        room_id = input("Room ID (optional): ").strip()
        room_id = int(room_id) if room_id else None
        
        result = MemberService.schedule_pt_session(
            member_id, trainer_id, session_date, start_time, end_time, room_id
        )
        self.print_result(result)
    
    def register_for_class(self):
        """Register for group class"""
        print("\n--- Register for Group Class ---")
        member_id = int(input("Member ID: ").strip())
        class_id = int(input("Class ID: ").strip())
        
        result = MemberService.register_for_class(member_id, class_id)
        self.print_result(result)
    
    def cancel_class_registration(self):
        """Cancel class registration"""
        print("\n--- Cancel Class Registration ---")
        registration_id = int(input("Registration ID: ").strip())
        
        result = MemberService.cancel_class_registration(registration_id)
        self.print_result(result)
    
    def trainer_menu(self):
        """Trainer operations menu"""
        while True:
            self.print_header("Trainer Functions")
            print("1. Set Availability")
            print("2. View My Schedule")
            print("3. Search Member")
            print("4. View Member Profile")
            print("0. Back to Main Menu")
            
            choice = input("\nSelect option (0-4): ").strip()
            
            if choice == '1':
                self.set_availability()
            elif choice == '2':
                self.view_trainer_schedule()
            elif choice == '3':
                self.search_member()
            elif choice == '4':
                self.view_member_profile()
            elif choice == '0':
                break
            else:
                print("Invalid choice.")
            
            input("\nPress Enter to continue...")
    
    def set_availability(self):
        """Set trainer availability"""
        print("\n--- Set Availability ---")
        trainer_id = int(input("Trainer ID: ").strip())
        
        print("Type: 1=Recurring (day of week), 2=Specific date")
        avail_type = input("Type (1 or 2): ").strip()
        
        start_str = input("Start Time (HH:MM): ").strip()
        start_time = datetime.strptime(start_str, "%H:%M").time()
        
        end_str = input("End Time (HH:MM): ").strip()
        end_time = datetime.strptime(end_str, "%H:%M").time()
        
        if avail_type == '1':
            day_of_week = input("Day of Week (e.g., Monday): ").strip()
            result = TrainerService.set_availability(
                trainer_id, start_time, end_time, day_of_week=day_of_week
            )
        else:
            date_str = input("Date (YYYY-MM-DD): ").strip()
            avail_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            result = TrainerService.set_availability(
                trainer_id, start_time, end_time, available_date=avail_date
            )
        
        self.print_result(result)
    
    def view_trainer_schedule(self):
        """View trainer schedule"""
        print("\n--- Trainer Schedule ---")
        trainer_id = int(input("Trainer ID: ").strip())
        
        result = TrainerService.view_schedule(trainer_id)
        if result['success']:
            print(f"\nTrainer: {result['trainer_name']}")
            
            print("\n--- Availability Slots ---")
            if result.get('availabilities'):
                table = []
                for a in result['availabilities']:
                    if a['day_of_week']:
                        table.append([a['day_of_week'], 'Recurring', a['start_time'], a['end_time']])
                    else:
                        table.append([str(a['date']), 'Specific', a['start_time'], a['end_time']])
                print(tabulate(table, headers=[
                    'Date/Day', 'Type', 'Start', 'End'
                ], tablefmt='grid'))
            else:
                print("No availability slots set.")
            
            print("\n--- PT Sessions ---")
            if result['pt_sessions']:
                table = [[s['date'], s['start_time'], s['end_time'], 
                         s['member_id'], s['room_id']] 
                         for s in result['pt_sessions']]
                print(tabulate(table, headers=[
                    'Date', 'Start', 'End', 'Member ID', 'Room'
                ], tablefmt='grid'))
            else:
                print("No PT sessions scheduled.")
            
            print("\n--- Group Classes ---")
            if result['group_classes']:
                table = [[c['date'], c['class_name'], c['start_time'], 
                         c['end_time'], c['enrollment']] 
                         for c in result['group_classes']]
                print(tabulate(table, headers=[
                    'Date', 'Class', 'Start', 'End', 'Enrollment'
                ], tablefmt='grid'))
            else:
                print("No group classes scheduled.")
        else:
            self.print_result(result)
    
    def search_member(self):
        """Search for member by name"""
        print("\n--- Search Member ---")
        search_name = input("Enter member name: ").strip()
        
        result = TrainerService.search_member(search_name)
        if result['success']:
            for member in result['members']:
                print(f"\n--- {member['name']} ---")
                print(f"ID: {member['member_id']}")
                print(f"Email: {member['email']}")
                print(f"Phone: {member['phone']}")
                
                if member['active_goals']:
                    print("\nActive Goals:")
                    for goal in member['active_goals']:
                        print(f"  - {goal['goal_type']}: {goal['current_value']} → {goal['target_value']}")
                
                if member['latest_metric']:
                    print("\nLatest Metrics:")
                    m = member['latest_metric']
                    print(f"  Weight: {m['weight']} kg, Heart Rate: {m['heart_rate']} bpm")
        else:
            self.print_result(result)
    
    def view_member_profile(self):
        """View detailed member profile"""
        print("\n--- View Member Profile ---")
        member_id = int(input("Member ID: ").strip())
        
        result = TrainerService.get_member_profile(member_id)
        if result['success']:
            info = result['member_info']
            print(f"\nName: {info['name']}")
            print(f"Email: {info['email']}")
            print(f"Phone: {info['phone']}")
            print(f"DOB: {info['date_of_birth']}")
            print(f"Gender: {info['gender']}")
            
            print("\n--- Goals ---")
            for goal in result['goals']:
                print(f"{goal['goal_type']}: {goal['current_value']} → {goal['target_value']} ({goal['status']})")
            
            print("\n--- Recent Metrics ---")
            if result['recent_metrics']:
                table = [[m['recorded_date'], m['weight'], m['heart_rate'], m['body_fat_percentage']] 
                         for m in result['recent_metrics']]
                print(tabulate(table, headers=['Date', 'Weight', 'HR', 'BF%'], tablefmt='grid'))
        else:
            self.print_result(result)
    
    def admin_menu(self):
        """Administrative operations menu"""
        while True:
            self.print_header("Administrative Functions")
            print("1. Create Room")
            print("2. Check Room Availability")
            print("3. View Room Schedule")
            print("4. Add Equipment")
            print("5. Log Maintenance Issue")
            print("6. Update Maintenance Status")
            print("7. View Maintenance Records")
            print("8. Create Group Class")
            print("9. Update Group Class")
            print("10. Cancel Group Class")
            print("11. Create Bill")
            print("12. Add Bill Line Item")
            print("13. Process Payment")
            print("14. View Bill Details")
            print("15. View All Bills")
            print("0. Back to Main Menu")
            
            choice = input("\nSelect option (0-15): ").strip()
            
            if choice == '1':
                self.create_room()
            elif choice == '2':
                self.check_room_availability()
            elif choice == '3':
                self.view_room_schedule()
            elif choice == '4':
                self.add_equipment()
            elif choice == '5':
                self.log_maintenance()
            elif choice == '6':
                self.update_maintenance()
            elif choice == '7':
                self.view_maintenance()
            elif choice == '8':
                self.create_group_class()
            elif choice == '9':
                self.update_group_class()
            elif choice == '10':
                self.cancel_group_class()
            elif choice == '11':
                self.create_bill()
            elif choice == '12':
                self.add_bill_item()
            elif choice == '13':
                self.process_payment()
            elif choice == '14':
                self.view_bill_details()
            elif choice == '15':
                self.view_all_bills()
            elif choice == '0':
                break
            else:
                print("Invalid choice.")
            
            input("\nPress Enter to continue...")
    
    def create_room(self):
        """Create a new room"""
        print("\n--- Create Room ---")
        room_name = input("Room Name: ").strip()
        capacity = int(input("Capacity: ").strip())
        room_type = input("Room Type (optional): ").strip() or None
        
        result = AdminService.create_room(room_name, capacity, room_type)
        self.print_result(result)
    
    def check_room_availability(self):
        """Check room availability"""
        print("\n--- Check Room Availability ---")
        room_id = int(input("Room ID: ").strip())
        
        date_str = input("Date (YYYY-MM-DD): ").strip()
        check_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        
        start_str = input("Start Time (HH:MM): ").strip()
        start_time = datetime.strptime(start_str, "%H:%M").time()
        
        end_str = input("End Time (HH:MM): ").strip()
        end_time = datetime.strptime(end_str, "%H:%M").time()
        
        result = AdminService.check_room_availability(room_id, check_date, start_time, end_time)
        self.print_result(result)
    
    def view_room_schedule(self):
        """View room schedule"""
        print("\n--- Room Schedule ---")
        room_id = int(input("Room ID: ").strip())
        
        date_str = input("Date (YYYY-MM-DD): ").strip()
        check_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        
        result = AdminService.get_room_schedule(room_id, check_date)
        if result['success']:
            print(f"\nRoom {room_id} Schedule for {check_date}")
            
            print("\n--- PT Sessions ---")
            if result['pt_sessions']:
                table = [[s['start_time'], s['end_time'], s['member_id'], s['trainer_id']] 
                         for s in result['pt_sessions']]
                print(tabulate(table, headers=['Start', 'End', 'Member', 'Trainer'], tablefmt='grid'))
            
            print("\n--- Group Classes ---")
            if result['classes']:
                table = [[c['class_name'], c['start_time'], c['end_time'], c['enrollment']] 
                         for c in result['classes']]
                print(tabulate(table, headers=['Class', 'Start', 'End', 'Enrollment'], tablefmt='grid'))
        else:
            self.print_result(result)
    
    def add_equipment(self):
        """Add equipment"""
        print("\n--- Add Equipment ---")
        equipment_name = input("Equipment Name: ").strip()
        room_id = input("Room ID (optional): ").strip()
        room_id = int(room_id) if room_id else None
        
        result = AdminService.add_equipment(equipment_name, room_id)
        self.print_result(result)
    
    def log_maintenance(self):
        """Log maintenance issue"""
        print("\n--- Log Maintenance Issue ---")
        equipment_id = int(input("Equipment ID: ").strip())
        issue_description = input("Issue Description: ").strip()
        admin_id = input("Reported By (Admin ID, optional): ").strip()
        admin_id = int(admin_id) if admin_id else None
        
        result = AdminService.log_maintenance_issue(equipment_id, issue_description, admin_id)
        self.print_result(result)
    
    def update_maintenance(self):
        """Update maintenance status"""
        print("\n--- Update Maintenance Status ---")
        maintenance_id = int(input("Maintenance ID: ").strip())
        print("Status: pending, in_progress, completed")
        status = input("New Status: ").strip()
        notes = input("Resolution Notes (optional): ").strip() or None
        
        result = AdminService.update_maintenance_status(maintenance_id, status, notes)
        self.print_result(result)
    
    def view_maintenance(self):
        """View maintenance records"""
        print("\n--- Maintenance Records ---")
        status_filter = input("Filter by status (optional): ").strip() or None
        
        result = AdminService.get_maintenance_records(status_filter)
        if result['success']:
            if result['records']:
                table = [[r['maintenance_id'], r['equipment_name'], r['status'], 
                         r['reported_date'], r['resolved_date']] 
                         for r in result['records']]
                print(tabulate(table, headers=[
                    'ID', 'Equipment', 'Status', 'Reported', 'Resolved'
                ], tablefmt='grid'))
            else:
                print("No maintenance records found.")
        else:
            self.print_result(result)
    
    def create_group_class(self):
        """Create group class"""
        print("\n--- Create Group Class ---")
        class_name = input("Class Name: ").strip()
        trainer_id = int(input("Trainer ID: ").strip())
        room_id = int(input("Room ID: ").strip())
        
        date_str = input("Class Date (YYYY-MM-DD): ").strip()
        class_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        
        start_str = input("Start Time (HH:MM): ").strip()
        start_time = datetime.strptime(start_str, "%H:%M").time()
        
        end_str = input("End Time (HH:MM): ").strip()
        end_time = datetime.strptime(end_str, "%H:%M").time()
        
        capacity = int(input("Capacity: ").strip())
        description = input("Description (optional): ").strip() or None
        
        result = AdminService.create_group_class(
            class_name, trainer_id, room_id, class_date,
            start_time, end_time, capacity, description
        )
        self.print_result(result)
    
    def update_group_class(self):
        """Update group class"""
        print("\n--- Update Group Class ---")
        class_id = int(input("Class ID: ").strip())
        
        print("Leave blank to keep current value:")
        class_name = input("Class Name: ").strip() or None
        capacity = input("Capacity: ").strip()
        capacity = int(capacity) if capacity else None
        
        updates = {}
        if class_name: updates['class_name'] = class_name
        if capacity: updates['capacity'] = capacity
        
        result = AdminService.update_group_class(class_id, **updates)
        self.print_result(result)
    
    def cancel_group_class(self):
        """Cancel group class"""
        print("\n--- Cancel Group Class ---")
        class_id = int(input("Class ID: ").strip())
        
        result = AdminService.cancel_group_class(class_id)
        self.print_result(result)
    
    def create_bill(self):
        """Create bill"""
        print("\n--- Create Bill ---")
        member_id = int(input("Member ID: ").strip())
        
        result = AdminService.create_bill(member_id)
        self.print_result(result)
        if result['success']:
            print(f"Bill ID: {result['bill_id']}")
    
    def add_bill_item(self):
        """Add bill line item"""
        print("\n--- Add Bill Line Item ---")
        bill_id = int(input("Bill ID: ").strip())
        description = input("Description: ").strip()
        amount = float(input("Amount: ").strip())
        
        result = AdminService.add_bill_line_item(bill_id, description, amount)
        self.print_result(result)
    
    def process_payment(self):
        """Process payment"""
        print("\n--- Process Payment ---")
        bill_id = int(input("Bill ID: ").strip())
        amount = float(input("Amount: ").strip())
        print("Payment Method: cash, credit_card, debit_card, bank_transfer, online")
        payment_method = input("Method: ").strip()
        
        result = AdminService.process_payment(bill_id, amount, payment_method)
        self.print_result(result)
        if result['success']:
            print(f"Remaining Balance: ${result['remaining_balance']:.2f}")
    
    def view_bill_details(self):
        """View bill details"""
        print("\n--- Bill Details ---")
        bill_id = int(input("Bill ID: ").strip())
        
        result = AdminService.get_bill_details(bill_id)
        if result['success']:
            print(f"\nBill ID: {result['bill_id']}")
            print(f"Member ID: {result['member_id']}")
            print(f"Date: {result['bill_date']}")
            print(f"Status: {result['payment_status']}")
            print(f"Total: ${result['total_amount']:.2f}")
            
            print("\n--- Line Items ---")
            if result['line_items']:
                table = [[i['description'], f"${i['amount']:.2f}", i['date']] 
                         for i in result['line_items']]
                print(tabulate(table, headers=['Description', 'Amount', 'Date'], tablefmt='grid'))
            
            print("\n--- Payments ---")
            if result['payments']:
                table = [[p['payment_date'], p['payment_method'], 
                         f"${p['amount']:.2f}", p['transaction_reference']] 
                         for p in result['payments']]
                print(tabulate(table, headers=['Date', 'Method', 'Amount', 'Reference'], tablefmt='grid'))
            
            print(f"\nTotal Paid: ${result['total_paid']:.2f}")
            print(f"Balance Due: ${result['balance_due']:.2f}")
        else:
            self.print_result(result)
    
    def view_all_bills(self):
        """View all bills"""
        print("\n--- All Bills ---")
        member_id = input("Filter by Member ID (optional): ").strip()
        member_id = int(member_id) if member_id else None
        
        status = input("Filter by Status (optional): ").strip() or None
        
        result = AdminService.get_all_bills(member_id, status)
        if result['success']:
            if result['bills']:
                table = [[b['bill_id'], b['member_name'], b['bill_date'], 
                         f"${b['total_amount']:.2f}", b['payment_status']] 
                         for b in result['bills']]
                print(tabulate(table, headers=[
                    'Bill ID', 'Member', 'Date', 'Amount', 'Status'
                ], tablefmt='grid'))
            else:
                print("No bills found.")
        else:
            self.print_result(result)

def main():
    """Main entry point"""
    try:
        cli = FitnessClubCLI()
        cli.main_menu()
    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()

