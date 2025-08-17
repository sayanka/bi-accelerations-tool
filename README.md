# BI Accelerations Automation Tool

A comprehensive automation platform that combines Gen AI capabilities, Test Data Management, and CI Readiness features to accelerate business intelligence and testing processes.

## 🚀 Features

### Gen AI Track
- **Test Reference Chat Bot**: AI-powered assistance for test-related queries
- **Autonomous Test Case Identification**: AI-driven test case discovery
- **Autonomous Test Case Prioritization**: Smart ranking of test cases
- **Autonomous TC Creation**: Automated test case generation
- **Test Case Dynamic Adaptation**: Real-time test case optimization
- **Self Healing**: Automated test recovery and maintenance

### Test Data Management
- **Centralized Test Data Repository**: Single source of truth for test data
- **Automated Test Data Generation**: API-driven data creation
- **Cross-Environment Data Utilization**: Seamless data sharing
- **Integrated UI and API Scripts**: Unified data setup interface

### CI Readiness
- **Headless and Parallel Execution**: Scalable test execution
- **Scheduled Off-Hours Execution**: Resource optimization
- **Jira Integration**: Seamless project management
- **Docker Containerization**: Consistent execution environments
- **Custom Dashboard**: Transparent reporting and monitoring
- **Automated Alerts**: Proactive notification system

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Dashboard │    │  Gen AI Service │    │ Test Data Mgmt  │
│   (React/TS)    │    │   (FastAPI)     │    │   (FastAPI)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │  Core Engine    │
                    │   (FastAPI)     │
                    └─────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Database      │
                    │ (PostgreSQL +   │
                    │    Redis)       │
                    └─────────────────┘
```

## 🛠️ Tech Stack

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy
- **Frontend**: React 18, TypeScript, Tailwind CSS
- **Database**: PostgreSQL 15, Redis 7
- **AI/ML**: OpenAI API, scikit-learn, pandas
- **Testing**: pytest, Selenium, Playwright
- **Containerization**: Docker, Docker Compose
- **CI/CD**: GitHub Actions
- **Monitoring**: Prometheus, Grafana

## 🚀 Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd bi-accelerations-tool
   ```

2. **Start with Docker Compose**
   ```bash
   docker-compose up -d
   ```

3. **Access the dashboard**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 📁 Project Structure

```
bi-accelerations-tool/
├── backend/                 # FastAPI backend services
│   ├── core/               # Core engine
│   ├── gen_ai/             # Gen AI service
│   ├── test_data/          # Test data management
│   ├── ci_integration/     # CI readiness features
│   └── shared/             # Shared utilities
├── frontend/                # React frontend
├── infrastructure/          # Docker, deployment configs
├── tests/                   # Test suites
└── docs/                    # Documentation
```

## 🔧 Development Setup

1. **Python Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Database Setup**
   ```bash
   # PostgreSQL setup
   createdb bi_accelerations
   
   # Redis setup
   redis-server
   ```

3. **Environment Variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific test categories
pytest tests/test_gen_ai/
pytest tests/test_test_data/
pytest tests/test_ci_integration/
```

## 📊 Monitoring

- **Health Checks**: `/health` endpoints for all services
- **Metrics**: Prometheus metrics collection
- **Logging**: Structured logging with correlation IDs
- **Alerting**: Automated notifications for failures

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the documentation in `/docs`
- Review the API documentation at `/docs`
