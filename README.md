# Health and Fitness Club Management System

A comprehensive database-driven fitness club management system built with PostgreSQL and Python using SQLAlchemy ORM.

## 📋 Project Overview

This system provides a complete solution for managing a modern fitness center with support for:
- **Member Management**: Registration, profile management, fitness goals, health metrics tracking
- **Trainer Operations**: Availability scheduling, session management, member lookup
- **Administrative Functions**: Room booking, equipment maintenance, class management, billing

## 🏗️ Architecture

### Technology Stack
- **Database**: PostgreSQL 12+
- **ORM**: SQLAlchemy 2.0
- **Language**: Python 3.8+
- **Interface**: Command-line (CLI)

### Database Design
The system uses a fully normalized relational database with:
- **13 Entities**: Member, Trainer, AdminStaff, FitnessGoal, HealthMetric, Room, Equipment, EquipmentMaintenance, TrainerAvailability, PersonalTrainingSession, GroupClass, ClassRegistration, Bill, BillLineItem, Payment
- **Multiple Relationships**: One-to-many, many-to-many (through junction tables)
- **Constraints**: Foreign keys, check constraints, unique constraints
- **1 View**: MemberDashboard (aggregates member data)
- **2 Triggers**: Automatic enrollment count updates, automatic bill total calculation
- **9 Indexes**: Optimized for common queries

## 🎯 Implemented Features

### Member Functions (8 operations)
1. ✅ **User Registration** - Create new member with unique email validation
2. ✅ **Profile Management** - Update personal details
3. ✅ **Add Fitness Goal** - Set and track fitness objectives
4. ✅ **Log Health Metric** - Record time-stamped health data (weight, heart rate, etc.)
5. ✅ **View Health History** - Retrieve historical health metrics
6. ✅ **Dashboard** - Comprehensive member summary view
7. ✅ **PT Session Scheduling** - Book/reschedule training with availability validation
8. ✅ **Group Class Registration** - Register for classes with capacity management

### Trainer Functions (4 operations)
1. ✅ **Set Availability** - Define time windows with overlap prevention
2. ✅ **View Schedule** - See all assigned PT sessions and classes
3. ✅ **Search Member** - Case-insensitive name search
4. ✅ **View Member Profile** - Read-only access to member data

### Administrative Functions (11 operations)
1. ✅ **Create Room** - Add new facility spaces
2. ✅ **Check Room Availability** - Validate room booking conflicts
3. ✅ **View Room Schedule** - See all bookings for a room
4. ✅ **Add Equipment** - Register new equipment
5. ✅ **Log Maintenance Issue** - Report equipment problems
6. ✅ **Update Maintenance Status** - Track repair progress
7. ✅ **View Maintenance Records** - List all maintenance activities
8. ✅ **Create Group Class** - Schedule new classes with room/trainer assignment
9. ✅ **Update Group Class** - Modify class details
10. ✅ **Billing & Payment** - Generate bills, add line items, process payments
11. ✅ **View Bills** - List and filter billing records

**Total: 23 distinct operations** (exceeds requirement of 8)

## 📊 ER Model Highlights

### Core Entities
- **Users**: Member, Trainer, AdminStaff (separate tables for role-specific attributes)
- **Health**: FitnessGoal, HealthMetric (historical tracking with timestamps)
- **Facility**: Room, Equipment, EquipmentMaintenance
- **Sessions**: PersonalTrainingSession, GroupClass, ClassRegistration
- **Billing**: Bill, BillLineItem, Payment

### Key Relationships
- Member → FitnessGoal (1:N)
- Member → HealthMetric (1:N) - historical tracking
- Member → PersonalTrainingSession (1:N)
- Member → ClassRegistration (1:N)
- Trainer → TrainerAvailability (1:N)
- Trainer → PersonalTrainingSession (1:N)
- Trainer → GroupClass (1:N)
- Room → Equipment (1:N)
- Equipment → EquipmentMaintenance (1:N)
- GroupClass ↔ Member (N:M via ClassRegistration)
- Member → Bill (1:N)
- Bill → Payment (1:N)

## 🔧 Setup Instructions

### Prerequisites
- PostgreSQL 12 or higher
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or extract the project**
```bash
cd fitness-club-system
```

2. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up PostgreSQL database**
```bash
# Create database
createdb fitness_club

# Or using psql
psql -U postgres
CREATE DATABASE fitness_club;
\q
```

4. **Configure database connection**
Create a `.env` file in the project root (use `.env.example` as template):
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=fitness_club
DB_USER=postgres
DB_PASSWORD=your_password
```

5. **Initialize database schema**
```bash
psql -U postgres -d fitness_club -f schema.sql
```

This will create:
- All tables with proper constraints
- Sample data for testing
- View (MemberDashboard)
- Triggers (enrollment count, bill total)
- Indexes for performance

### Running the Application

```bash
python main.py
```

The CLI will present three main menus:
1. Member Functions
2. Trainer Functions  
3. Administrative Functions

## 💡 Usage Examples

### Member Registration
```
Select Member Functions → Register New Member
Enter email, password, name, and optional details
System validates unique email and creates account
```

### Schedule Personal Training
```
Member Functions → Schedule PT Session
Enter member ID, trainer ID, date, and time
System validates trainer availability and room conflicts
Automatically books session if constraints satisfied
```

### Process Payment
```
Admin Functions → Create Bill → Add Line Items → Process Payment
System calculates total via trigger
Records payment and updates bill status
```

## 🗂️ ORM Implementation (Bonus)

This project extensively uses **SQLAlchemy ORM** for all database operations:

### Entity Mapping
All database tables are mapped to Python classes with:
- Declarative base configuration
- Relationship definitions (one-to-many, many-to-many)
- Back-population for bidirectional navigation
- Cascade delete operations

### Example Entity Class
```python
class Member(Base):
    __tablename__ = 'member'
    member_id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    # ... other columns
    
    # Relationships
    fitness_goals = relationship('FitnessGoal', back_populates='member')
    health_metrics = relationship('HealthMetric', back_populates='member')
```

### Benefits Demonstrated
- ✅ No raw SQL in application code (except schema creation)
- ✅ Type-safe database operations
- ✅ Automatic relationship management
- ✅ Session-based transaction handling
- ✅ Query abstraction with SQLAlchemy expressions
- ✅ Lazy/eager loading of relationships

### ORM Usage Statistics
- **13 entity classes** fully mapped
- **All CRUD operations** through ORM
- **Complex queries** using SQLAlchemy filters, joins, aggregations
- **Transaction management** with session commit/rollback
- **Constraint validation** at both ORM and database levels

## 📈 Database Features

### Views
**MemberDashboard**: Aggregates member statistics including total classes, PT sessions, active goals, and latest health metrics.

### Triggers
1. **class_enrollment_trigger**: Automatically updates GroupClass.current_enrollment when members register/cancel
2. **bill_total_trigger**: Automatically recalculates Bill.total_amount when line items are added/removed

### Indexes
Optimized queries for:
- Member/trainer email lookups
- Health metric history retrieval
- Class registrations by member
- PT session scheduling
- Trainer availability checks

## 🧪 Testing the System

### Sample Data Included
The schema.sql includes sample data:
- 3 Members (john.doe@email.com, jane.smith@email.com, mike.wilson@email.com)
- 2 Trainers (sarah.trainer@gym.com, alex.coach@gym.com)
- 1 Admin (admin@gym.com)
- 4 Rooms
- 3 Equipment items
- Sample fitness goals and health metrics

### Test Scenarios

#### 1. Member Workflow
- Register new member
- Add fitness goal (e.g., weight loss)
- Log health metrics
- View dashboard
- Schedule PT session
- Register for group class

#### 2. Trainer Workflow
- Set availability (recurring or specific dates)
- View schedule
- Search for member
- View member profile and progress

#### 3. Admin Workflow
- Create group class
- Check room availability
- Log equipment maintenance
- Create bill and add charges
- Process payment

## 📂 Project Structure

```
fitness-club-system/
├── models/
│   ├── __init__.py
│   ├── base.py              # SQLAlchemy base configuration
│   ├── member.py            # Member, FitnessGoal, HealthMetric
│   ├── trainer.py           # Trainer, TrainerAvailability
│   ├── admin.py             # AdminStaff
│   ├── facility.py          # Room, Equipment, EquipmentMaintenance
│   ├── session.py           # PT Session, GroupClass, Registration
│   └── billing.py           # Bill, BillLineItem, Payment
├── services/
│   ├── __init__.py
│   ├── member_service.py    # Member business logic
│   ├── trainer_service.py   # Trainer business logic
│   └── admin_service.py     # Admin business logic
├── schema.sql               # Database schema and sample data
├── main.py                  # CLI application
├── config.py                # Database configuration
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
└── README.md               # This file
```

## 🎓 Learning Outcomes Demonstrated

1. **Database Design**: Normalized schema, entity relationships, constraints
2. **ORM Mastery**: SQLAlchemy entity mapping, relationships, queries
3. **Business Logic**: Service layer separation, transaction management
4. **Data Integrity**: Constraints, triggers, validation
5. **User Interface**: Role-based CLI with comprehensive operations
6. **Performance**: Strategic indexing, efficient queries
7. **Best Practices**: Modular code, separation of concerns, error handling

## 📝 Requirements Fulfillment

### Solo Project Requirements
| Requirement | Target | Achieved |
|------------|--------|----------|
| Entities | 6+ | ✅ 13 |
| Relationships | 5+ | ✅ 12+ |
| Operations | 8 total | ✅ 23 |
| Member Functions | 4+ | ✅ 8 |
| Trainer Functions | 2+ | ✅ 4 |
| Admin Functions | 2+ | ✅ 11 |
| View | 1 | ✅ 1 (MemberDashboard) |
| Trigger | 1 | ✅ 2 |
| Index | 1 | ✅ 9 |
| ORM Integration | Bonus | ✅ Complete |

## 🚀 Advanced Features

- **Historical Data Tracking**: Health metrics stored with timestamps, never overwritten
- **Conflict Prevention**: Overlapping session/room booking detection
- **Capacity Management**: Automatic enforcement of class size limits
- **Cascading Operations**: Proper deletion handling with CASCADE
- **Flexible Scheduling**: Support for both recurring and one-time availability
- **Comprehensive Billing**: Line-item tracking with automatic total calculation

## 🔒 Data Integrity

- Foreign key constraints ensure referential integrity
- Check constraints validate data ranges and enums
- Unique constraints prevent duplicate registrations
- Triggers maintain data consistency automatically
- ORM validations at application layer

## 📞 Support

For questions or issues with this project, refer to:
- Database schema: `schema.sql`
- ORM models: `models/` directory
- Business logic: `services/` directory
- Application entry point: `main.py`

---

**Project Type**: Solo Database Systems Project  
**Database**: PostgreSQL with full normalization  
**ORM**: SQLAlchemy 2.0 (Bonus Implementation)  
**Language**: Python 3.8+  
**Total Operations**: 23 (exceeds minimum requirement)

