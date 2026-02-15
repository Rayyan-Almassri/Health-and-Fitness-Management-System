"""
Trainer Service - Implements all trainer-related business operations
"""
from datetime import datetime, date, time
from sqlalchemy import and_, or_, func
from models import (
    Session, Trainer, TrainerAvailability, PersonalTrainingSession,
    GroupClass, Member, FitnessGoal, HealthMetric
)

class TrainerService:
    """Service class for trainer operations"""
    
    @staticmethod
    def set_availability(trainer_id, start_time, end_time, day_of_week=None, available_date=None):
        """
        Set Availability: Define time windows for training sessions
        Prevents overlapping time slots
        """
        session = Session()
        try:
            # Verify trainer exists
            trainer = session.query(Trainer).filter_by(trainer_id=trainer_id).first()
            if not trainer:
                return {'success': False, 'message': 'Trainer not found'}
            
            # Check for overlapping availability
            overlap_query = session.query(TrainerAvailability).filter(
                TrainerAvailability.trainer_id == trainer_id,
                or_(
                    and_(
                        TrainerAvailability.start_time <= start_time,
                        TrainerAvailability.end_time > start_time
                    ),
                    and_(
                        TrainerAvailability.start_time < end_time,
                        TrainerAvailability.end_time >= end_time
                    ),
                    and_(
                        TrainerAvailability.start_time >= start_time,
                        TrainerAvailability.end_time <= end_time
                    )
                )
            )
            
            # Filter by day_of_week or specific date
            if day_of_week:
                overlap_query = overlap_query.filter(
                    TrainerAvailability.day_of_week == day_of_week
                )
            if available_date:
                overlap_query = overlap_query.filter(
                    TrainerAvailability.available_date == available_date
                )
            
            if overlap_query.first():
                return {'success': False, 'message': 'Time slot overlaps with existing availability'}
            
            # Create availability record
            availability = TrainerAvailability(
                trainer_id=trainer_id,
                start_time=start_time,
                end_time=end_time,
                day_of_week=day_of_week,
                available_date=available_date
            )
            
            session.add(availability)
            session.commit()
            
            return {
                'success': True,
                'message': 'Availability set successfully',
                'availability_id': availability.availability_id
            }
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Failed to set availability: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def get_availability(trainer_id):
        """
        Get all availability slots for a trainer
        """
        session = Session()
        try:
            availabilities = session.query(TrainerAvailability)\
                .filter_by(trainer_id=trainer_id)\
                .order_by(TrainerAvailability.available_date, TrainerAvailability.start_time)\
                .all()
            
            result = []
            for a in availabilities:
                result.append({
                    'availability_id': a.availability_id,
                    'day_of_week': a.day_of_week,
                    'start_time': str(a.start_time),
                    'end_time': str(a.end_time),
                    'available_date': a.available_date
                })
            
            return {'success': True, 'availabilities': result}
        except Exception as e:
            return {'success': False, 'message': f'Failed to get availability: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def update_availability(availability_id, start_time=None, end_time=None):
        """
        Update existing availability slot
        """
        session = Session()
        try:
            availability = session.query(TrainerAvailability)\
                .filter_by(availability_id=availability_id).first()
            
            if not availability:
                return {'success': False, 'message': 'Availability slot not found'}
            
            if start_time:
                availability.start_time = start_time
            if end_time:
                availability.end_time = end_time
            
            session.commit()
            return {'success': True, 'message': 'Availability updated successfully'}
        except Exception as e:
            session.rollback()
            return {'success': False, 'message': f'Update failed: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def view_schedule(trainer_id, start_date=None, end_date=None):
        """
        Schedule View: See assigned PT sessions and group classes
        """
        session = Session()
        try:
            trainer = session.query(Trainer).filter_by(trainer_id=trainer_id).first()
            if not trainer:
                return {'success': False, 'message': 'Trainer not found'}
            
            # Default to current date onwards
            if not start_date:
                start_date = date.today()
            if not end_date:
                # Show next 30 days by default
                from datetime import timedelta
                end_date = start_date + timedelta(days=30)
            
            # Get PT sessions
            pt_sessions = session.query(PersonalTrainingSession)\
                .filter(
                    PersonalTrainingSession.trainer_id == trainer_id,
                    PersonalTrainingSession.session_date >= start_date,
                    PersonalTrainingSession.session_date <= end_date,
                    PersonalTrainingSession.status == 'scheduled'
                )\
                .order_by(PersonalTrainingSession.session_date, PersonalTrainingSession.start_time)\
                .all()
            
            # Get group classes
            group_classes = session.query(GroupClass)\
                .filter(
                    GroupClass.trainer_id == trainer_id,
                    GroupClass.class_date >= start_date,
                    GroupClass.class_date <= end_date,
                    GroupClass.status == 'scheduled'
                )\
                .order_by(GroupClass.class_date, GroupClass.start_time)\
                .all()
            
            # Get availability slots in date range
            availabilities = session.query(TrainerAvailability)\
                .filter(
                    TrainerAvailability.trainer_id == trainer_id,
                    or_(
                        TrainerAvailability.available_date.between(start_date, end_date),
                        TrainerAvailability.day_of_week.isnot(None)  # Recurring slots
                    )
                )\
                .order_by(TrainerAvailability.available_date, TrainerAvailability.start_time)\
                .all()
            
            schedule = {
                'success': True,
                'trainer_name': f"{trainer.first_name} {trainer.last_name}",
                'availabilities': [
                    {
                        'availability_id': a.availability_id,
                        'day_of_week': a.day_of_week,
                        'date': a.available_date,
                        'start_time': str(a.start_time),
                        'end_time': str(a.end_time)
                    } for a in availabilities
                ],
                'pt_sessions': [
                    {
                        'session_id': s.session_id,
                        'member_id': s.member_id,
                        'date': s.session_date,
                        'start_time': str(s.start_time),
                        'end_time': str(s.end_time),
                        'room_id': s.room_id
                    } for s in pt_sessions
                ],
                'group_classes': [
                    {
                        'class_id': c.class_id,
                        'class_name': c.class_name,
                        'date': c.class_date,
                        'start_time': str(c.start_time),
                        'end_time': str(c.end_time),
                        'enrollment': f"{c.current_enrollment}/{c.capacity}",
                        'room_id': c.room_id
                    } for c in group_classes
                ]
            }
            
            return schedule
        except Exception as e:
            return {'success': False, 'message': f'Failed to view schedule: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def search_member(search_name):
        """
        Member Lookup: Search member by name (case-insensitive)
        Returns current goal and last metric
        """
        session = Session()
        try:
            # Case-insensitive search
            search_pattern = f"%{search_name.lower()}%"
            members = session.query(Member).filter(
                or_(
                    func.lower(Member.first_name).like(search_pattern),
                    func.lower(Member.last_name).like(search_pattern),
                    func.lower(func.concat(Member.first_name, ' ', Member.last_name)).like(search_pattern)
                )
            ).all()
            
            if not members:
                return {'success': False, 'message': 'No members found'}
            
            results = []
            for member in members:
                # Get active goals
                active_goals = session.query(FitnessGoal)\
                    .filter_by(member_id=member.member_id, status='active')\
                    .all()
                
                # Get latest metric
                latest_metric = session.query(HealthMetric)\
                    .filter_by(member_id=member.member_id)\
                    .order_by(HealthMetric.recorded_date.desc())\
                    .first()
                
                member_data = {
                    'member_id': member.member_id,
                    'name': f"{member.first_name} {member.last_name}",
                    'email': member.email,
                    'phone': member.phone,
                    'active_goals': [
                        {
                            'goal_type': g.goal_type,
                            'target_value': float(g.target_value) if g.target_value else None,
                            'current_value': float(g.current_value) if g.current_value else None,
                            'target_date': g.target_date
                        } for g in active_goals
                    ],
                    'latest_metric': None
                }
                
                if latest_metric:
                    member_data['latest_metric'] = {
                        'recorded_date': latest_metric.recorded_date,
                        'weight': float(latest_metric.weight) if latest_metric.weight else None,
                        'height': float(latest_metric.height) if latest_metric.height else None,
                        'body_fat_percentage': float(latest_metric.body_fat_percentage) 
                            if latest_metric.body_fat_percentage else None,
                        'heart_rate': latest_metric.heart_rate,
                        'blood_pressure': latest_metric.blood_pressure
                    }
                
                results.append(member_data)
            
            return {'success': True, 'members': results}
        except Exception as e:
            return {'success': False, 'message': f'Search failed: {str(e)}'}
        finally:
            session.close()
    
    @staticmethod
    def get_member_profile(member_id):
        """
        View detailed member profile (read-only for trainers)
        """
        session = Session()
        try:
            member = session.query(Member).filter_by(member_id=member_id).first()
            if not member:
                return {'success': False, 'message': 'Member not found'}
            
            # Get fitness goals
            goals = session.query(FitnessGoal)\
                .filter_by(member_id=member_id)\
                .order_by(FitnessGoal.created_date.desc())\
                .all()
            
            # Get recent health metrics
            metrics = session.query(HealthMetric)\
                .filter_by(member_id=member_id)\
                .order_by(HealthMetric.recorded_date.desc())\
                .limit(5)\
                .all()
            
            profile = {
                'success': True,
                'member_info': {
                    'member_id': member.member_id,
                    'name': f"{member.first_name} {member.last_name}",
                    'email': member.email,
                    'phone': member.phone,
                    'date_of_birth': member.date_of_birth,
                    'gender': member.gender
                },
                'goals': [
                    {
                        'goal_id': g.goal_id,
                        'goal_type': g.goal_type,
                        'target_value': float(g.target_value) if g.target_value else None,
                        'current_value': float(g.current_value) if g.current_value else None,
                        'target_date': g.target_date,
                        'status': g.status
                    } for g in goals
                ],
                'recent_metrics': [
                    {
                        'recorded_date': m.recorded_date,
                        'weight': float(m.weight) if m.weight else None,
                        'height': float(m.height) if m.height else None,
                        'body_fat_percentage': float(m.body_fat_percentage) if m.body_fat_percentage else None,
                        'heart_rate': m.heart_rate,
                        'blood_pressure': m.blood_pressure
                    } for m in metrics
                ]
            }
            
            return profile
        except Exception as e:
            return {'success': False, 'message': f'Failed to get profile: {str(e)}'}
        finally:
            session.close()

