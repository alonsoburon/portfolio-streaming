# 🚀 Real-time E-commerce Analytics Pipeline

A complete real-time streaming analytics pipeline for e-commerce events, featuring Kafka streaming, real-time processing, anomaly detection, and interactive dashboards.

## 📋 Overview

This project demonstrates a production-ready streaming data pipeline that:
- **Generates** realistic e-commerce events (page views, cart actions, purchases)
- **Streams** events through Kafka topics with proper partitioning
- **Processes** events in real-time with analytics and anomaly detection
- **Stores** data in SQLite and Parquet for analysis
- **Visualizes** metrics through an interactive Streamlit dashboard

![Dashboard](dashboard.png)

## 🏗️ Architecture

```
Event Simulator → Kafka Producer → Kafka Topics → Consumer → Processing Engine
                                                           ↓
                                                    Storage Layer
                                                    (SQLite + Parquet)
                                                           ↓
                                                  Streamlit Dashboard
```

### Components

1. **Event Simulator**: Generates realistic user behavior patterns
2. **Kafka Streaming**: Embedded Kafka for message queuing
3. **Processing Engine**: Real-time analytics and anomaly detection
4. **Storage Layer**: SQLite for operational data, Parquet for analytics
5. **Dashboard**: Interactive real-time visualization

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) - Fast Python package manager
- Docker and Docker Compose
- 4GB+ RAM

### Installation

1. **Install uv** (if not already installed)
   ```bash
   # Windows
   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
   
   # macOS/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd portfolio-streaming
   ```

3. **Install Python dependencies**
   ```bash
   uv sync
   ```

4. **Start Kafka**
   ```bash
   # Docker Compose V2 (newer)
   docker compose up -d
   
   # Or Docker Compose V1 (if V2 not available)
   docker-compose up -d
   ```

5. **Run the pipeline**
   ```bash
   uv run python run.py --mode both
   ```

6. **Launch the dashboard** (in a separate terminal)
   ```bash
   uv run streamlit run src/dashboard/app.py
   ```

7. **Open your browser**
   - Dashboard: http://localhost:8501

## 📊 Usage

### Running the Pipeline

**Run everything** (producer + consumer):
```bash
uv run python run.py --mode both
```

**Run only the producer**:
```bash
uv run python run.py --mode producer --event-rate 20
```

**Run only the consumer**:
```bash
uv run python run.py --mode consumer
```

### Configuration

Edit `config/settings.py` to customize:
- Event generation rate
- Anomaly detection thresholds
- Product catalog
- Database paths

### Environment Variables

```bash
export EVENT_RATE=10              # Events per second
export ANOMALY_RATE=0.05          # 5% anomaly rate
export KAFKA_BOOTSTRAP_SERVERS=localhost:9092
```

### Data Management

**Check storage usage**:
```bash
uv run python cleanup_data.py --stats
```

**Force cleanup**:
```bash
uv run python cleanup_data.py --force
```

**Automatic cleanup**: Runs every 6 hours or when database exceeds 100MB

## 📁 Project Structure

```
portfolio-streaming/
├── src/
│   ├── simulator/          # Event generation
│   ├── streaming/          # Kafka producer/consumer
│   ├── processing/         # Analytics & anomaly detection
│   ├── storage/            # Database & Parquet
│   └── dashboard/          # Streamlit UI
├── config/                 # Configuration files
├── data/                   # Generated data
├── tests/                  # Unit tests
├── docker/                 # Docker files
├── docker-compose.yml      # Kafka setup
├── pyproject.toml          # Python dependencies (uv)
└── run.py                  # Main entry point
```

## 🎯 Features

### Event Simulator
- Realistic user behavior patterns
- Multiple event types (page views, cart actions, purchases)
- Peak hours and weekend traffic simulation
- Configurable anomaly injection

### Streaming Pipeline
- Kafka topics for different event types
- Automatic topic creation
- Error handling and retry logic
- Message compression (Snappy)

### Analytics Engine
- Real-time metrics calculation
- Conversion funnel tracking
- Time-window aggregations
- Top products analysis

### Anomaly Detection
- Statistical anomaly detection (Z-score)
- High-value transaction detection
- Rapid purchase pattern detection
- Bot behavior identification

### Dashboard
- Real-time metrics display
- Interactive charts (Plotly)
- Event stream table
- Auto-refresh capability

## 🧪 Testing

Run tests:
```bash
uv run pytest tests/
```

Run specific test:
```bash
uv run pytest tests/test_simulator.py -v
```

## 🐳 Docker Deployment

**Build the image**:
```bash
docker build -t ecommerce-pipeline -f docker/Dockerfile .
```

**Run with Docker Compose**:
```bash
docker compose up
```

## 📈 Performance

- **Throughput**: 1000+ events/second
- **Latency**: < 100ms end-to-end
- **Storage**: Parquet compression ~10:1
- **Dashboard**: Manual refresh (no auto-refresh)
- **Data Limits**: 
  - Database: 100MB max
  - Parquet files: 50 files max
  - Memory: 10,000 events max
  - Retention: 7 days

## 🛠️ Development

### Code Style
```bash
uv run black src/
uv run flake8 src/
```

### Adding New Features

1. Event types: Add to `EventGenerator`
2. Analytics: Extend `RealTimeAnalytics`
3. Visualizations: Update `src/dashboard/app.py`

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## 📧 Contact

For questions or feedback, please open an issue.

## 🎓 Learning Resources

This project demonstrates:
- Event-driven architecture
- Stream processing patterns
- Real-time analytics
- Anomaly detection
- Data engineering best practices

Perfect for portfolio projects and learning modern data engineering!
