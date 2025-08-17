# 🚀 BI Accelerations Tool - Quick Start Guide

Get your comprehensive automation tool up and running in minutes!

## ⚡ Prerequisites

- **Docker & Docker Compose** (latest version)
- **Git** (for cloning the repository)
- **OpenAI API Key** (for Gen AI features)
- **Jira Credentials** (for CI integration - optional)

## 🚀 Quick Start (5 minutes)

### 1. Clone and Setup
```bash
# Clone the repository
git clone <your-repo-url>
cd bi-accelerations-tool

# Make startup script executable
chmod +x start.sh
```

### 2. Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your API keys
nano .env
```

**Required Configuration:**
```bash
# OpenAI API Key (required for Gen AI features)
OPENAI_API_KEY=sk-your-openai-api-key-here

# Jira Integration (optional)
JIRA_URL=https://your-domain.atlassian.net
JIRA_USERNAME=your-email@domain.com
JIRA_API_TOKEN=your-jira-api-token
```

### 3. Start the System
```bash
# Run the startup script
./start.sh
```

The script will:
- ✅ Check Docker status
- ✅ Create necessary directories
- ✅ Start all services
- ✅ Wait for services to be ready
- ✅ Show service URLs and status

### 4. Access Your Tools

Once startup is complete, access your automation tools:

| Service | URL | Purpose |
|---------|-----|---------|
| 🎯 **Main Dashboard** | http://localhost:3000 | Web interface for all features |
| 🔌 **API Backend** | http://localhost:8000 | REST API endpoints |
| 📚 **API Docs** | http://localhost:8000/docs | Interactive API documentation |
| 📊 **Metrics** | http://localhost:9090 | Prometheus monitoring |
| 📈 **Dashboards** | http://localhost:3001 | Grafana visualizations |

## 🎯 What You Get

### 🤖 Gen AI Track
- **AI Chat Bot**: Ask questions about testing and automation
- **Test Generation**: AI-powered test case creation
- **Smart Prioritization**: Intelligent test case ranking
- **Self-Healing**: Automated test recovery

### 📊 Test Data Management
- **Centralized Repository**: Single source of truth for test data
- **Auto-Generation**: Create test data using APIs
- **Cross-Environment**: Share data across different environments
- **Integrated Setup**: UI and API scripts for data management

### ⚙️ CI Readiness
- **Parallel Execution**: Run tests in parallel for speed
- **Off-Hours Scheduling**: Execute during low-usage times
- **Jira Integration**: Create issues automatically
- **Docker Support**: Containerized test execution
- **Custom Dashboards**: Real-time monitoring and reporting
- **Smart Alerts**: Proactive issue notification

## 🧪 Try It Out

### 1. Test the AI Chat Bot
```bash
# Send a test request to the AI service
curl -X POST "http://localhost:8000/api/v1/gen-ai/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-user-123",
    "session_id": "session-1",
    "message": "How can I create a test case for user login?"
  }'
```

### 2. Create Test Data
```bash
# Create a test data repository
curl -X POST "http://localhost:8000/api/v1/test-data/repository" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "User Test Data",
    "data_type": "user",
    "data_schema": {"type": "object", "properties": {"id": {"type": "integer"}}},
    "sample_data": [{"id": 1}],
    "environment": "test",
    "created_by": "test-user-123"
  }'
```

### 3. Execute Tests
```bash
# Run a test execution
curl -X POST "http://localhost:8000/api/v1/ci/execute/headless" \
  -H "Content-Type: application/json" \
  -d '{
    "test_case_ids": ["test-case-1"],
    "execution_config": {"parallel": true},
    "headless_mode": true,
    "executed_by": "test-user-123",
    "environment": "test"
  }'
```

## 🔍 Monitor Your System

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Check Health
```bash
# System health
curl http://localhost:8000/health

# Metrics
curl http://localhost:8000/metrics
```

### Service Status
```bash
# All services
docker-compose ps

# Service details
docker-compose top
```

## 🛠️ Development Mode

### Enable Auto-Reload
The backend automatically reloads when you make changes to Python files.

### Edit Configuration
- **Backend Config**: `backend/core/config.py`
- **Database Models**: `backend/core/database.py`
- **API Routes**: `backend/routers/`
- **Business Logic**: `backend/services/`

### Add New Features
1. Create new router in `backend/routers/`
2. Add schemas in `backend/schemas/`
3. Implement services in `backend/services/`
4. Update database models if needed
5. Test with the interactive API docs

## 🚨 Troubleshooting

### Common Issues

**Docker not running:**
```bash
# Start Docker Desktop or Docker daemon
sudo systemctl start docker  # Linux
# Or start Docker Desktop application
```

**Port conflicts:**
```bash
# Check what's using the ports
lsof -i :8000
lsof -i :3000
lsof -i :5432

# Stop conflicting services or change ports in docker-compose.yml
```

**Database connection issues:**
```bash
# Check PostgreSQL logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

**Service startup failures:**
```bash
# Check all service logs
docker-compose logs

# Restart specific service
docker-compose restart backend
```

### Reset Everything
```bash
# Stop and remove all containers
docker-compose down -v

# Remove all images
docker-compose down --rmi all

# Start fresh
./start.sh
```

## 📚 Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Customize Dashboards**: Configure Grafana at http://localhost:3001
3. **Add Your Tests**: Integrate your existing test suites
4. **Configure Alerts**: Set up monitoring and notifications
5. **Scale Up**: Deploy to production with Kubernetes

## 🆘 Need Help?

- 📖 **Documentation**: Check the README.md and PROJECT_STRUCTURE.md
- 🐛 **Issues**: Create an issue in the repository
- 💬 **Discussions**: Use the repository discussions
- 📧 **Support**: Contact the development team

---

**🎉 Congratulations!** You now have a fully functional BI Accelerations Tool running with all the features from your diagram. Start exploring the AI-powered testing capabilities, test data management, and CI readiness features!
