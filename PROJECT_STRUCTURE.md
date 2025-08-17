# BI Accelerations Tool - Project Structure

This document provides a comprehensive overview of the project structure and organization.

## 📁 Root Directory Structure

```
bi-accelerations-tool/
├── README.md                    # Main project documentation
├── PROJECT_STRUCTURE.md         # This file - detailed structure overview
├── requirements.txt             # Python dependencies
├── docker-compose.yml          # Docker services orchestration
├── start.sh                    # Startup script
├── .env.example               # Environment variables template
├── backend/                    # Backend services (Python/FastAPI)
├── frontend/                   # Frontend application (React/TypeScript)
├── infrastructure/             # Infrastructure configuration
├── tests/                      # Test suites
└── docs/                       # Additional documentation
```

## 🐍 Backend Structure (`/backend`)

### Core Application (`/backend/core/`)
```
core/
├── main.py                     # FastAPI application entry point
├── config.py                   # Configuration management
├── database.py                 # Database models and connection
└── celery_app.py              # Celery task queue configuration
```

**Key Components:**
- **main.py**: FastAPI app with middleware, CORS, and route registration
- **config.py**: Pydantic settings for all configuration variables
- **database.py**: SQLAlchemy models and async database connection
- **celery_app.py**: Background task processing and scheduling

### API Routers (`/backend/routers/`)
```
routers/
├── gen_ai.py                   # Gen AI service endpoints
├── test_data.py                # Test data management endpoints
├── ci_integration.py           # CI readiness endpoints
└── monitoring.py               # Health checks and metrics
```

**Router Functions:**
- **gen_ai.py**: AI-powered testing capabilities
- **test_data.py**: Centralized test data repository
- **ci_integration.py**: CI/CD and automation features
- **monitoring.py**: System health and performance monitoring

### Data Schemas (`/backend/schemas/`)
```
schemas/
├── gen_ai.py                   # Gen AI request/response models
├── test_data.py                # Test data models
├── ci_integration.py           # CI integration models
└── base.py                     # Common base models
```

**Schema Features:**
- Pydantic models for request/response validation
- Type hints and field validation
- Automatic API documentation generation

### Business Services (`/backend/services/`)
```
services/
├── ai_service.py               # AI/ML service implementation
├── test_data_service.py        # Test data management logic
├── test_execution_service.py   # Test execution engine
├── jira_integration_service.py # Jira integration
├── scheduling_service.py       # Task scheduling and automation
├── docker_service.py           # Docker container management
└── test_analysis_service.py    # Test analysis and optimization
```

**Service Responsibilities:**
- **ai_service.py**: OpenAI integration, test generation, prioritization
- **test_data_service.py**: Data generation, transformation, validation
- **test_execution_service.py**: Test execution, parallel processing
- **jira_integration_service.py**: Jira issue creation, project management
- **scheduling_service.py**: Off-hours execution, alert monitoring
- **docker_service.py**: Containerized test execution
- **test_analysis_service.py**: Test case analysis and adaptation

## 🎨 Frontend Structure (`/frontend`)

```
frontend/
├── public/                     # Static assets
├── src/                        # Source code
│   ├── components/             # Reusable UI components
│   ├── pages/                  # Page components
│   ├── services/               # API service calls
│   ├── hooks/                  # Custom React hooks
│   ├── utils/                  # Utility functions
│   ├── types/                  # TypeScript type definitions
│   └── App.tsx                 # Main application component
├── package.json                # Node.js dependencies
└── Dockerfile                  # Frontend container configuration
```

**Frontend Features:**
- React 18 with TypeScript
- Modern UI components with Tailwind CSS
- Responsive dashboard design
- Real-time updates and notifications

## 🐳 Infrastructure (`/infrastructure/`)

```
infrastructure/
├── init.sql                    # Database initialization script
├── prometheus.yml              # Prometheus metrics configuration
├── grafana/                    # Grafana dashboard provisioning
│   └── provisioning/           # Dashboard and datasource configs
└── docker/                     # Additional Docker configurations
```

**Infrastructure Components:**
- **init.sql**: PostgreSQL setup with sample data
- **prometheus.yml**: Metrics collection configuration
- **grafana/**: Monitoring dashboard setup

## 🧪 Testing Structure (`/tests/`)

```
tests/
├── unit/                       # Unit tests
├── integration/                # Integration tests
├── e2e/                        # End-to-end tests
├── fixtures/                   # Test data and fixtures
└── conftest.py                 # Pytest configuration
```

**Testing Strategy:**
- Unit tests for individual components
- Integration tests for API endpoints
- E2E tests for complete workflows
- Automated test execution in CI/CD

## 🔧 Configuration Files

### Docker Compose (`docker-compose.yml`)
- **PostgreSQL**: Primary database
- **Redis**: Caching and message broker
- **Backend**: FastAPI application
- **Frontend**: React application
- **Celery Workers**: Background task processing
- **Prometheus**: Metrics collection
- **Grafana**: Monitoring dashboards

### Environment Variables (`.env`)
- Database connections
- API keys (OpenAI, Jira)
- Service configurations
- Security settings

## 🚀 Service Architecture

### Backend Services
1. **Core Engine**: Main FastAPI application
2. **Gen AI Service**: AI-powered testing capabilities
3. **Test Data Service**: Centralized data management
4. **CI Integration Service**: CI/CD automation
5. **Monitoring Service**: Health checks and metrics

### Background Processing
- **Celery Workers**: Async task execution
- **Celery Beat**: Scheduled task management
- **Redis**: Message broker and result backend

### Data Flow
1. **API Requests** → FastAPI routers
2. **Business Logic** → Service layer
3. **Data Persistence** → PostgreSQL via SQLAlchemy
4. **Background Tasks** → Celery via Redis
5. **Monitoring** → Prometheus + Grafana

## 📊 Key Features by Module

### Gen AI Track
- Test Reference Chat Bot
- Autonomous Test Case Identification
- Test Case Prioritization
- Automated Test Case Generation
- Dynamic Test Case Adaptation
- Self-Healing Capabilities

### Test Data Management
- Centralized Repository
- Automated Data Generation
- Cross-Environment Utilization
- Integrated UI/API Scripts

### CI Readiness
- Headless/Parallel Execution
- Off-Hours Scheduling
- Jira Integration
- Docker Containerization
- Custom Dashboards
- Automated Alerts

## 🔒 Security Features

- JWT-based authentication
- Role-based access control
- Input validation and sanitization
- Secure API endpoints
- Environment-based configuration

## 📈 Monitoring & Observability

- Prometheus metrics collection
- Grafana dashboards
- Structured logging with structlog
- Health check endpoints
- Performance monitoring
- Alert management

## 🚀 Deployment Options

1. **Local Development**: Docker Compose
2. **Staging**: Docker Swarm or Kubernetes
3. **Production**: Kubernetes with Helm charts
4. **Cloud**: AWS ECS, GCP GKE, Azure AKS

## 🔄 Development Workflow

1. **Setup**: Run `./start.sh`
2. **Development**: Edit code, auto-reload enabled
3. **Testing**: Run `pytest` for test execution
4. **Building**: Docker images built automatically
5. **Deployment**: Use Docker Compose or Kubernetes

## 📚 Next Steps

1. **Complete Service Implementations**: Fill in missing service methods
2. **Frontend Development**: Build React dashboard components
3. **Testing**: Add comprehensive test coverage
4. **Documentation**: API documentation and user guides
5. **CI/CD Pipeline**: GitHub Actions or GitLab CI
6. **Production Deployment**: Kubernetes manifests and Helm charts

This structure provides a solid foundation for building a comprehensive automation tool that covers all the features mentioned in your BI Accelerations diagram.
