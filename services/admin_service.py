"""
Admin Service - Implements all administrative staff operations
"""
from datetime import datetime, date, time
from sqlalchemy import and_, or_, func
from sqlalchemy.exc import IntegrityError
from models import (
    Session, AdminStaff, Room, Equipment, EquipmentMaintenance,
    GroupClass, PersonalTrainingSession, Bill, BillLineItem, Payment,
    Member, Trainer
)

class AdminService:
    """Service class for administrative operations"""
    
    @staticmethod
    def create_room(room_name, capacity, room_type=None):
        """
        Create a new room
        """
        session = Session()
        try:
            room = Room(
                room_name=room_name,
                capacity=capacity,
                room_type=room_type,
                is_available=True
            )
            session.add(room)
            session.commit()
            
            return {
                'success': True,
                'message': 'Room created successfully',
                'room_id': room.room_id
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Failed to create room: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def check_room_availability(room_id, check_date, start_time, end_time):
        """
        Room Booking: Check if room is available at specified time
        """
        session = Session()
        try:
            room = session.query(Room).filter_by(room_id=room_id).first()
            if not room:
                return {'success': False, 'message': 'Room not found'}
            
            if not room.is_available:
                return {'success': False, 'message': 'Room is not available'}
            
            # Check for conflicting PT sessions
            pt_conflicts = session.query(PersonalTrainingSession).filter(
                PersonalTrainingSession.room_id == room_id,
                PersonalTrainingSession.session_date == check_date,
                PersonalTrainingSession.status == 'scheduled',
                or_(
                    and_(
                        PersonalTrainingSession.start_time <= start_time,
                        PersonalTrainingSession.end_time > start_time
                    ),
                    and_(
                        PersonalTrainingSession.start_time < end_time,
                        PersonalTrainingSession.end_time >= end_time
                    ),
                    and_(
                        PersonalTrainingSession.start_time >= start_time,
                        PersonalTrainingSession.end_time <= end_time
                    )
                )
            ).first()
            
            # Check for conflicting group classes
            class_conflicts = session.query(GroupClass).filter(
                GroupClass.room_id == room_id,
                GroupClass.class_date == check_date,
                GroupClass.status == 'scheduled',
                or_(
                    and_(
                        GroupClass.start_time <= start_time,
                        GroupClass.end_time > start_time
                    ),
                    and_(
                        GroupClass.start_time < end_time,
                        GroupClass.end_time >= end_time
                    ),
                    and_(
                        GroupClass.start_time >= start_time,
                        GroupClass.end_time <= end_time
                    )
                )
            ).first()
            
            if pt_conflicts or class_conflicts:
                return {
                    'success': False,
                    'available': False,
                    'message': 'Room is booked during this time'
                }
            
            return {
                'success': True,
                'available': True,
                'message': 'Room is available'
            }
        except Exception as e:
            return {'success': False, 'message': f'Check failed: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def get_room_schedule(room_id, check_date):
        """
        View room schedule for a specific date
        """
        session = Session()
        try:
            # Get all bookings for this room on this date
            pt_sessions = session.query(PersonalTrainingSession).filter(
                PersonalTrainingSession.room_id == room_id,
                PersonalTrainingSession.session_date == check_date,
                PersonalTrainingSession.status == 'scheduled'
            ).all()
            
            classes = session.query(GroupClass).filter(
                GroupClass.room_id == room_id,
                GroupClass.class_date == check_date,
                GroupClass.status == 'scheduled'
            ).all()
            
            schedule = {
                'success': True,
                'room_id': room_id,
                'date': check_date,
                'pt_sessions': [
                    {
                        'start_time': str(s.start_time),
                        'end_time': str(s.end_time),
                        'member_id': s.member_id,
                        'trainer_id': s.trainer_id
                    } for s in pt_sessions
                ],
                'classes': [
                    {
                        'class_name': c.class_name,
                        'start_time': str(c.start_time),
                        'end_time': str(c.end_time),
                        'trainer_id': c.trainer_id,
                        'enrollment': f"{c.current_enrollment}/{c.capacity}"
                    } for c in classes
                ]
            }
            
            return schedule
        except Exception as e:
            return {'success': False, 'message': f'Failed to get schedule: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def add_equipment(equipment_name, room_id=None, purchase_date=None):
        """
        Add new equipment
        """
        session = Session()
        try:
            equipment = Equipment(
                equipment_name=equipment_name,
                room_id=room_id,
                purchase_date=purchase_date,
                status='operational'
            )
            session.add(equipment)
            session.commit()
            
            return {
                'success': True,
                'message': 'Equipment added successfully',
                'equipment_id': equipment.equipment_id
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Failed to add equipment: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def log_maintenance_issue(equipment_id, issue_description, reported_by=None):
        """
        Equipment Maintenance: Log new maintenance issue
        """
        session = Session()
        try:
            equipment = session.query(Equipment).filter_by(equipment_id=equipment_id).first()
            if not equipment:
                return {'success': False, 'message': 'Equipment not found'}
            
            # Create maintenance record
            maintenance = EquipmentMaintenance(
                equipment_id=equipment_id,
                reported_by=reported_by,
                issue_description=issue_description,
                maintenance_status='pending'
            )
            session.add(maintenance)
            
            # Update equipment status
            equipment.status = 'under_maintenance'
            
            session.commit()
            
            return {
                'success': True,
                'message': 'Maintenance issue logged',
                'maintenance_id': maintenance.maintenance_id
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Failed to log issue: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def update_maintenance_status(maintenance_id, new_status, resolution_notes=None):
        """
        Equipment Maintenance: Update maintenance record status
        """
        session = Session()
        try:
            maintenance = session.query(EquipmentMaintenance)\
                .filter_by(maintenance_id=maintenance_id).first()
            
            if not maintenance:
                return {'success': False, 'message': 'Maintenance record not found'}
            
            maintenance.maintenance_status = new_status
            if resolution_notes:
                maintenance.resolution_notes = resolution_notes
            
            if new_status == 'completed':
                maintenance.resolved_date = datetime.now()
                # Update equipment status back to operational
                equipment = session.query(Equipment)\
                    .filter_by(equipment_id=maintenance.equipment_id).first()
                if equipment:
                    equipment.status = 'operational'
                    equipment.last_maintenance_date = date.today()
            
            session.commit()
            return {'success': True, 'message': 'Maintenance status updated'}
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Update failed: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def get_maintenance_records(status=None):
        """
        View equipment maintenance records
        """
        session = Session()
        try:
            query = session.query(EquipmentMaintenance)
            if status:
                query = query.filter_by(maintenance_status=status)
            
            records = query.order_by(EquipmentMaintenance.reported_date.desc()).all()
            
            result = []
            for r in records:
                equipment = session.query(Equipment).filter_by(equipment_id=r.equipment_id).first()
                result.append({
                    'maintenance_id': r.maintenance_id,
                    'equipment_name': equipment.equipment_name if equipment else 'Unknown',
                    'issue_description': r.issue_description,
                    'reported_date': r.reported_date,
                    'status': r.maintenance_status,
                    'resolved_date': r.resolved_date,
                    'resolution_notes': r.resolution_notes
                })
            
            return {'success': True, 'records': result}
        except Exception as e:
            return {'success': False, 'message': f'Failed to get records: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def create_group_class(class_name, trainer_id, room_id, class_date, 
                          start_time, end_time, capacity, description=None):
        """
        Class Management: Create new group fitness class
        """
        session = Session()
        try:
            # Verify trainer and room exist
            trainer = session.query(Trainer).filter_by(trainer_id=trainer_id).first()
            if not trainer:
                return {'success': False, 'message': 'Trainer not found'}
            
            room = session.query(Room).filter_by(room_id=room_id).first()
            if not room:
                return {'success': False, 'message': 'Room not found'}
            
            # Check room availability
            availability_check = AdminService.check_room_availability(
                room_id, class_date, start_time, end_time
            )
            if not availability_check.get('available', False):
                return {'success': False, 'message': 'Room not available at requested time'}
            
            # Create class
            group_class = GroupClass(
                class_name=class_name,
                description=description,
                trainer_id=trainer_id,
                room_id=room_id,
                class_date=class_date,
                start_time=start_time,
                end_time=end_time,
                capacity=capacity,
                current_enrollment=0,
                status='scheduled'
            )
            
            session.add(group_class)
            session.commit()
            
            return {
                'success': True,
                'message': 'Group class created successfully',
                'class_id': group_class.class_id
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Failed to create class: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def update_group_class(class_id, **kwargs):
        """
        Class Management: Update existing class details
        """
        session = Session()
        try:
            group_class = session.query(GroupClass).filter_by(class_id=class_id).first()
            if not group_class:
                return {'success': False, 'message': 'Class not found'}
            
            # Update allowed fields
            allowed_fields = ['class_name', 'description', 'trainer_id', 'room_id',
                            'class_date', 'start_time', 'end_time', 'capacity', 'status']
            
            for key, value in kwargs.items():
                if key in allowed_fields and value is not None:
                    setattr(group_class, key, value)
            
            session.commit()
            return {'success': True, 'message': 'Class updated successfully'}
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Update failed: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def cancel_group_class(class_id):
        """
        Class Management: Cancel a scheduled class
        """
        session = Session()
        try:
            group_class = session.query(GroupClass).filter_by(class_id=class_id).first()
            if not group_class:
                return {'success': False, 'message': 'Class not found'}
            
            group_class.status = 'cancelled'
            session.commit()
            
            return {'success': True, 'message': 'Class cancelled successfully'}
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Cancellation failed: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def create_bill(member_id):
        """
        Billing & Payment: Create new bill for member
        """
        session = Session()
        try:
            member = session.query(Member).filter_by(member_id=member_id).first()
            if not member:
                return {'success': False, 'message': 'Member not found'}
            
            bill = Bill(
                member_id=member_id,
                total_amount=0.00,
                payment_status='pending'
            )
            
            session.add(bill)
            session.commit()
            
            return {
                'success': True,
                'message': 'Bill created successfully',
                'bill_id': bill.bill_id
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Failed to create bill: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def add_bill_line_item(bill_id, description, amount):
        """
        Billing & Payment: Add line item to bill (trigger updates total)
        """
        session = Session()
        try:
            bill = session.query(Bill).filter_by(bill_id=bill_id).first()
            if not bill:
                return {'success': False, 'message': 'Bill not found'}
            
            line_item = BillLineItem(
                bill_id=bill_id,
                description=description,
                amount=amount
            )
            
            session.add(line_item)
            session.commit()  # Trigger will update bill total_amount
            
            return {
                'success': True,
                'message': 'Line item added successfully',
                'line_item_id': line_item.line_item_id
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Failed to add line item: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def process_payment(bill_id, amount, payment_method, transaction_reference=None):
        """
        Billing & Payment: Record payment for a bill (simulated)
        """
        session = Session()
        try:
            bill = session.query(Bill).filter_by(bill_id=bill_id).first()
            if not bill:
                return {'success': False, 'message': 'Bill not found'}
            
            # Create payment record
            payment = Payment(
                bill_id=bill_id,
                amount=amount,
                payment_method=payment_method,
                transaction_reference=transaction_reference or f"TXN_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            )
            
            session.add(payment)
            
            # Calculate total payments
            total_paid = session.query(func.sum(Payment.amount))\
                .filter_by(bill_id=bill_id).scalar() or 0
            total_paid = float(total_paid) + float(amount)
            
            # Update bill status
            if total_paid >= float(bill.total_amount):
                bill.payment_status = 'paid'
            
            session.commit()
            
            return {
                'success': True,
                'message': 'Payment processed successfully',
                'payment_id': payment.payment_id,
                'remaining_balance': float(bill.total_amount) - total_paid
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Payment processing failed: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def get_bill_details(bill_id):
        """
        View detailed bill information
        """
        session = Session()
        try:
            bill = session.query(Bill).filter_by(bill_id=bill_id).first()
            if not bill:
                return {'success': False, 'message': 'Bill not found'}
            
            # Get line items
            line_items = session.query(BillLineItem)\
                .filter_by(bill_id=bill_id).all()
            
            # Get payments
            payments = session.query(Payment)\
                .filter_by(bill_id=bill_id).all()
            
            total_paid = sum(float(p.amount) for p in payments)
            
            result = {
                'success': True,
                'bill_id': bill.bill_id,
                'member_id': bill.member_id,
                'bill_date': bill.bill_date,
                'total_amount': float(bill.total_amount),
                'payment_status': bill.payment_status,
                'line_items': [
                    {
                        'description': li.description,
                        'amount': float(li.amount),
                        'date': li.item_date
                    } for li in line_items
                ],
                'payments': [
                    {
                        'payment_id': p.payment_id,
                        'amount': float(p.amount),
                        'payment_method': p.payment_method,
                        'payment_date': p.payment_date,
                        'transaction_reference': p.transaction_reference
                    } for p in payments
                ],
                'total_paid': total_paid,
                'balance_due': float(bill.total_amount) - total_paid
            }
            
            return result
        except Exception as e:
            return {'success': False, 'message': f'Failed to get bill details: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def get_all_bills(member_id=None, status=None):
        """
        View all bills, optionally filtered by member or status
        """
        session = Session()
        try:
            query = session.query(Bill)
            
            if member_id:
                query = query.filter_by(member_id=member_id)
            if status:
                query = query.filter_by(payment_status=status)
            
            bills = query.order_by(Bill.bill_date.desc()).all()
            
            result = []
            for bill in bills:
                member = session.query(Member).filter_by(member_id=bill.member_id).first()
                result.append({
                    'bill_id': bill.bill_id,
                    'member_name': f"{member.first_name} {member.last_name}" if member else 'Unknown',
                    'bill_date': bill.bill_date,
                    'total_amount': float(bill.total_amount),
                    'payment_status': bill.payment_status
                })
            
            return {'success': True, 'bills': result}
        except Exception as e:
            return {'success': False, 'message': f'Failed to get bills: {str(e)}'}
        finally:
            session.close()

