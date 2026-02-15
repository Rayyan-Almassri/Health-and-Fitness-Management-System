"""
Member Service - Implements all member-related business operations
"""
from datetime import datetime, date, time
from sqlalchemy import func, and_, or_
from sqlalchemy.exc import IntegrityError
from models import (
    Session, Member, FitnessGoal, HealthMetric, 
    PersonalTrainingSession, GroupClass, ClassRegistration,
    TrainerAvailability, Room
)

class MemberService:
    """Service class for member operations"""
    
    @staticmethod
    def register_member(email, password, first_name, last_name, date_of_birth=None, 
                       gender=None, phone=None, address=None):
        """
        User Registration: Create a new member with unique email
        """
        session = Session()
        try:
            # Check if email already exists
            existing = session.query(Member).filter_by(email=email).first()
            if existing:
                return {'success': False, 'message': 'Email already registered'}
            
            # Create new member
            new_member = Member(
                email=email,
                password_hash=f"hashed_{password}",  # In production, use proper hashing
                first_name=first_name,
                last_name=last_name,
                date_of_birth=date_of_birth,
                gender=gender,
                phone=phone,
                address=address
            )
            
            session.add(new_member)
            session.commit()
            
            return {
                'success': True, 
                'message': 'Registration successful',
                'member_id': new_member.member_id
            }
        except IntegrityError:
            session.rollback()
            return {'success': False, 'message': 'Registration failed - database error'}
        finally:
            session.close()
    
    @staticmethod
    def update_profile(member_id, **kwargs):
        """
        Profile Management: Update personal details
        Allowed fields: first_name, last_name, phone, address, gender
        """
        session = Session()
        try:
            member = session.query(Member).filter_by(member_id=member_id).first()
            if not member:
                return {'success': False, 'message': 'Member not found'}
            
            # Update allowed fields
            allowed_fields = ['first_name', 'last_name', 'phone', 'address', 'gender']
            for key, value in kwargs.items():
                if key in allowed_fields and value is not None:
                    setattr(member, key, value)
            
            session.commit()
            return {'success': True, 'message': 'Profile updated successfully'}
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Update failed: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def add_fitness_goal(member_id, goal_type, target_value, current_value=None, target_date=None):
        """
        Profile Management: Set fitness goals
        """
        session = Session()
        try:
            # Verify member exists
            member = session.query(Member).filter_by(member_id=member_id).first()
            if not member:
                return {'success': False, 'message': 'Member not found'}
            
            goal = FitnessGoal(
                member_id=member_id,
                goal_type=goal_type,
                target_value=target_value,
                current_value=current_value,
                target_date=target_date,
                status='active'
            )
            
            session.add(goal)
            session.commit()
            
            return {
                'success': True, 
                'message': 'Fitness goal added successfully',
                'goal_id': goal.goal_id
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Failed to add goal: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def log_health_metric(member_id, weight=None, height=None, body_fat_percentage=None,
                         heart_rate=None, blood_pressure=None, notes=None):
        """
        Health History: Log new health metrics (time-stamped, not overwriting)
        """
        session = Session()
        try:
            # Verify member exists
            member = session.query(Member).filter_by(member_id=member_id).first()
            if not member:
                return {'success': False, 'message': 'Member not found'}
            
            metric = HealthMetric(
                member_id=member_id,
                weight=weight,
                height=height,
                body_fat_percentage=body_fat_percentage,
                heart_rate=heart_rate,
                blood_pressure=blood_pressure,
                notes=notes
            )
            
            session.add(metric)
            session.commit()
            
            return {
                'success': True, 
                'message': 'Health metric logged successfully',
                'metric_id': metric.metric_id
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Failed to log metric: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def get_health_history(member_id, limit=10):
        """
        Health History: Retrieve historical health metrics
        """
        session = Session()
        try:
            metrics = session.query(HealthMetric)\
                .filter_by(member_id=member_id)\
                .order_by(HealthMetric.recorded_date.desc())\
                .limit(limit)\
                .all()
            
            result = []
            for m in metrics:
                result.append({
                    'metric_id': m.metric_id,
                    'recorded_date': m.recorded_date,
                    'weight': float(m.weight) if m.weight else None,
                    'height': float(m.height) if m.height else None,
                    'body_fat_percentage': float(m.body_fat_percentage) if m.body_fat_percentage else None,
                    'heart_rate': m.heart_rate,
                    'blood_pressure': m.blood_pressure,
                    'notes': m.notes
                })
            
            return {'success': True, 'metrics': result}
        except Exception as e:
            return {'success': False, 'message': f'Failed to retrieve history: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def get_dashboard(member_id):
        """
        Dashboard: Show member's summary including latest metrics, goals, and sessions
        """
        session = Session()
        try:
            member = session.query(Member).filter_by(member_id=member_id).first()
            if not member:
                return {'success': False, 'message': 'Member not found'}
            
            # Latest health metric
            latest_metric = session.query(HealthMetric)\
                .filter_by(member_id=member_id)\
                .order_by(HealthMetric.recorded_date.desc())\
                .first()
            
            # Active goals
            active_goals = session.query(FitnessGoal)\
                .filter_by(member_id=member_id, status='active')\
                .all()
            
            # Class attendance count
            class_count = session.query(func.count(ClassRegistration.registration_id))\
                .filter(
                    ClassRegistration.member_id == member_id,
                    ClassRegistration.attendance_status.in_(['attended', 'registered'])
                ).scalar()
            
            # Upcoming PT sessions
            upcoming_sessions = session.query(PersonalTrainingSession)\
                .filter(
                    PersonalTrainingSession.member_id == member_id,
                    PersonalTrainingSession.status == 'scheduled',
                    PersonalTrainingSession.session_date >= date.today()
                ).order_by(PersonalTrainingSession.session_date).limit(5).all()
            
            dashboard = {
                'success': True,
                'member_info': {
                    'name': f"{member.first_name} {member.last_name}",
                    'email': member.email,
                    'membership_status': member.membership_status
                },
                'latest_metrics': {
                    'weight': float(latest_metric.weight) if latest_metric and latest_metric.weight else None,
                    'heart_rate': latest_metric.heart_rate if latest_metric else None,
                    'recorded_date': latest_metric.recorded_date if latest_metric else None
                },
                'active_goals_count': len(active_goals),
                'active_goals': [
                    {
                        'goal_type': g.goal_type,
                        'target_value': float(g.target_value) if g.target_value else None,
                        'current_value': float(g.current_value) if g.current_value else None,
                        'target_date': g.target_date
                    } for g in active_goals
                ],
                'total_classes': class_count,
                'upcoming_sessions': [
                    {
                        'session_id': s.session_id,
                        'date': s.session_date,
                        'start_time': s.start_time,
                        'trainer_id': s.trainer_id
                    } for s in upcoming_sessions
                ]
            }
            
            return dashboard
        except Exception as e:
            return {'success': False, 'message': f'Failed to load dashboard: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def schedule_pt_session(member_id, trainer_id, session_date, start_time, end_time, room_id=None):
        """
        PT Session Scheduling: Book personal training with availability validation
        """
        session = Session()
        try:
            # Verify member and trainer exist
            member = session.query(Member).filter_by(member_id=member_id).first()
            if not member:
                return {'success': False, 'message': 'Member not found'}
            
            # Check trainer availability
            # Convert date to day of week for recurring availability check
            day_name = session_date.strftime('%A')
            
            trainer_available = session.query(TrainerAvailability).filter(
                TrainerAvailability.trainer_id == trainer_id,
                or_(
                    and_(
                        TrainerAvailability.day_of_week == day_name,
                        TrainerAvailability.start_time <= start_time,
                        TrainerAvailability.end_time >= end_time
                    ),
                    and_(
                        TrainerAvailability.available_date == session_date,
                        TrainerAvailability.start_time <= start_time,
                        TrainerAvailability.end_time >= end_time
                    )
                )
            ).first()
            
            if not trainer_available:
                return {'success': False, 'message': 'Trainer not available at requested time'}
            
            # Check for conflicting sessions (room or trainer)
            conflict_filters = [
                PersonalTrainingSession.session_date == session_date,
                PersonalTrainingSession.status == 'scheduled'
            ]
            
            # Add trainer conflict check
            if room_id is not None:
                conflict_filters.append(
                    or_(
                        PersonalTrainingSession.trainer_id == trainer_id,
                        PersonalTrainingSession.room_id == room_id
                    )
                )
            else:
                conflict_filters.append(PersonalTrainingSession.trainer_id == trainer_id)
            
            conflicts = session.query(PersonalTrainingSession).filter(
                *conflict_filters,
                or_(
                    and_(
                        PersonalTrainingSession.start_time <= start_time,
                        PersonalTrainingSession.end_time > start_time
                    ),
                    and_(
                        PersonalTrainingSession.start_time < end_time,
                        PersonalTrainingSession.end_time >= end_time
                    )
                )
            ).first()
            
            if conflicts:
                return {'success': False, 'message': 'Time slot conflicts with existing session'}
            
            # Create session
            pt_session = PersonalTrainingSession(
                member_id=member_id,
                trainer_id=trainer_id,
                room_id=room_id,
                session_date=session_date,
                start_time=start_time,
                end_time=end_time,
                status='scheduled'
            )
            
            session.add(pt_session)
            session.commit()
            
            return {
                'success': True, 
                'message': 'Personal training session scheduled successfully',
                'session_id': pt_session.session_id
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Scheduling failed: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def reschedule_pt_session(session_id, new_date=None, new_start_time=None, new_end_time=None):
        """
        PT Session Scheduling: Reschedule existing session
        """
        session = Session()
        try:
            pt_session = session.query(PersonalTrainingSession).filter_by(session_id=session_id).first()
            if not pt_session:
                return {'success': False, 'message': 'Session not found'}
            
            if pt_session.status != 'scheduled':
                return {'success': False, 'message': 'Can only reschedule scheduled sessions'}
            
            # Update session details
            if new_date:
                pt_session.session_date = new_date
            if new_start_time:
                pt_session.start_time = new_start_time
            if new_end_time:
                pt_session.end_time = new_end_time
            
            session.commit()
            return {'success': True, 'message': 'Session rescheduled successfully'}
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Rescheduling failed: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def register_for_class(member_id, class_id):
        """
        Group Class Registration: Register for class if capacity permits
        """
        session = Session()
        try:
            # Check if class exists and has capacity
            group_class = session.query(GroupClass).filter_by(class_id=class_id).first()
            if not group_class:
                return {'success': False, 'message': 'Class not found'}
            
            if group_class.status != 'scheduled':
                return {'success': False, 'message': 'Class is not available for registration'}
            
            if group_class.current_enrollment >= group_class.capacity:
                return {'success': False, 'message': 'Class is full'}
            
            # Check if already registered
            existing = session.query(ClassRegistration).filter_by(
                member_id=member_id, 
                class_id=class_id
            ).first()
            
            if existing:
                return {'success': False, 'message': 'Already registered for this class'}
            
            # Create registration (trigger will update enrollment count)
            registration = ClassRegistration(
                member_id=member_id,
                class_id=class_id,
                attendance_status='registered'
            )
            
            session.add(registration)
            session.commit()
            
            return {
                'success': True, 
                'message': 'Successfully registered for class',
                'registration_id': registration.registration_id
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Registration failed: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def cancel_class_registration(registration_id):
        """
        Group Class Registration: Cancel class registration
        """
        session = Session()
        try:
            registration = session.query(ClassRegistration).filter_by(
                registration_id=registration_id
            ).first()
            
            if not registration:
                return {'success': False, 'message': 'Registration not found'}
            
            if registration.attendance_status == 'attended':
                return {'success': False, 'message': 'Cannot cancel attended class'}
            
            # Update status (trigger will adjust enrollment)
            registration.attendance_status = 'cancelled'
            session.commit()
            
            return {'success': True, 'message': 'Class registration cancelled'}
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Cancellation failed: {str(e)}'}
        finally:
            session.close()

