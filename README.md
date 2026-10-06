🌾 KisanRakshak AI
Detect Early. Act Smart. Save Crops.

AI-powered agricultural intelligence platform for early detection, risk prediction, pest monitoring, and actionable crop-health management.

🌱 Overview

KisanRakshak AI is an AI-powered agricultural intelligence platform designed to help farmers and agricultural extension workers detect crop diseases and pest infestations at an early stage.

Instead of relying only on leaf-image classification, the platform combines multiple sources of agricultural intelligence:

🌿 Crop leaf images
🐛 Pest-trap images
🌦️ Weather conditions
🌱 Crop stage
📍 Farm location
📊 Historical disease and pest data
📈 Risk prediction
🗺️ Geospatial hotspot monitoring
👨‍🌾 Expert validation
🧪 Laboratory referral
🔔 Alerts and advisories
🔄 Follow-up monitoring

The goal is to transform raw agricultural data into practical decision-support information for farmers.

The project addresses Smart India Hackathon Problem Statement 26131 — “Early detection and management of crop diseases and pest infestations.”

🎯 Problem Statement

Crop diseases and pest infestations can spread rapidly and cause significant agricultural losses when they are detected too late.

Traditional approaches may depend on:

Manual inspection
Delayed expert consultation
Limited access to agricultural experts
Weather conditions that are not considered together with crop observations
Lack of continuous monitoring
Limited regional disease surveillance

KisanRakshak AI aims to provide an integrated platform that helps identify potential crop-health problems earlier and supports farmers with actionable information.

💡 Our Solution

KisanRakshak AI follows an end-to-end agricultural intelligence workflow:

Farmer
   ↓
Register Farm
   ↓
Select Crop
   ↓
Upload Leaf / Pest Image
   ↓
AI Analysis
   ↓
Disease / Pest Detection
   ↓
Weather + Crop + Location Analysis
   ↓
Risk Prediction
   ↓
Geospatial Risk Analysis
   ↓
Expert Validation (if required)
   ↓
Actionable Advisory
   ↓
Farmer Action
   ↓
Follow-up Monitoring
   ↓
Updated Crop Health

The platform combines:

IMAGE
   +
PEST TRAP
   +
WEATHER
   +
CROP STAGE
   +
LOCATION
   +
HISTORICAL DATA
   +
EXPERT VALIDATION
        ↓
    DIAGNOSIS
        +
   RISK FORECAST
        +
 HOTSPOT DETECTION
        +
ACTIONABLE ADVISORY
        +
FOLLOW-UP MONITORING

This multi-factor approach makes the platform more than a simple image-classification system.

🚀 Key Features
🌿 AI Disease Detection

Farmers can upload crop images for AI-assisted disease analysis.

The workflow includes:

Image upload
Drag-and-drop support
Camera capture
Image preview
AI analysis
Disease identification
Confidence score
Severity estimation
Symptoms
Recommended actions
Follow-up monitoring

Example:

Disease: Tomato Early Blight
Confidence: 92%
Severity: Medium
Risk: High

Users can also:

View full analysis
Scan another image
Ask an expert




🐛 Pest Detection

The platform supports pest monitoring through pest-trap images.

Features include:

Pest-trap image upload
Camera capture
Pest identification
Pest counting
Confidence score
Severity
Outbreak risk
Recommended action
Historical comparison




🌦️ Risk Prediction

KisanRakshak AI combines environmental and agricultural factors to estimate crop-health risk.

The system can display:

3-day disease risk
7-day disease risk
Pest outbreak probability
Weather influence
Crop-stage influence
Historical trends
Risk factors
Prediction confidence

Risk levels:

LOW
MEDIUM
HIGH
CRITICAL

Risk levels are displayed using both text and visual indicators, so users do not have to rely only on color.

🗺️ Geospatial Hotspot Monitoring

The platform provides an interactive agricultural risk map.

It can visualize:

Farm locations
Nearby farms
Disease hotspots
Pest hotspots
Risk regions

Users can filter the map by:

Disease
Pest
Crop
Date
Risk level

Map markers are data-driven rather than decorative.

👨‍🔬 Expert Validation

AI predictions should not always be treated as final diagnoses.

KisanRakshak AI provides an expert-validation workflow containing:

AI prediction
AI confidence
Expert status
Expert comments
Corrected diagnosis
Verification history
Timestamp
Laboratory referral

For low-confidence predictions, the system clearly communicates:

“AI confidence is low. Expert or laboratory verification is recommended.”




🔔 Alerts & Advisories

The platform can provide:

Disease alerts
Pest alerts
Weather alerts
Inspection reminders
Follow-up reminders
Expert responses
Laboratory referrals

Example:

High humidity may increase disease risk
in the next 48 hours.




📊 Farmer Dashboard

The farmer dashboard provides a centralized view of crop health.

It includes:

Farm Health Score
Disease Risk
Pest Risk
Weather
Active Alerts
Recent Scans
Recommended Actions
Crop Health Overview
Risk Trends
Nearby Hotspots
Follow-up Tasks
Recent Activity

Example:

Farm Health       82 / 100
Disease Risk      Medium
Pest Risk         Low
Temperature       28°C
Humidity          72%




👨‍🌾 Farmer Management

Farm registration captures important agricultural information such as:

Farmer name
Crop
Variety
Farm location
GPS location
Sowing date
Crop stage
Farm size
Soil type
Irrigation type

The interface also supports validation, loading states, errors, and successful registration states.

📚 Farm History

Farmers can track their crop-health history through:

Previous scans
Disease history
Pest history
Risk history
Crop-health history
Actions taken
Follow-up outcomes
Timeline

This enables continuous monitoring rather than one-time diagnosis.

🏢 Extension Worker / Admin Dashboard

The platform also provides a monitoring interface for agricultural extension workers and administrators.

It can display:

Total monitored farms
Disease cases
Pest cases
Active hotspots
Pending expert validations
Regional trends
Surveillance coverage
Recent alerts
Response activity
Disease distribution

The dashboard supports tables, charts, maps, and filters.

🌍 Multilingual Support

KisanRakshak AI is designed with a centralized translation architecture.

Supported languages:

🇬🇧 English
🇮🇳 Gujarati
🇮🇳 Hindi
🇮🇳 Marathi

A language selector allows users to switch between supported languages.

Translations are centralized instead of being hardcoded throughout individual components.

📈 Analytics

The platform is designed to provide interactive and responsive charts including:

Disease Risk Trend
Pest Risk Trend
Weather Trend
Crop Health Trend
Regional Outbreak Trend
Farm Health Trend




🧠 AI Safety & Uncertainty

KisanRakshak AI is designed as a decision-support system, not an unquestionable diagnostic authority.

When AI confidence is low, the platform communicates uncertainty and recommends expert or laboratory verification.

AI confidence is low.
Expert or laboratory verification is recommended.

Recommendations are presented as decision-support information rather than guaranteed facts.

🛠️ Technology Stack
Frontend
React
TypeScript
Tailwind CSS
shadcn/ui
Framer Motion
Lucide React
UI / UX
Responsive layouts
Reusable components
Accessible forms
Interactive charts
Interactive maps
Data-driven tables
Loading / error / empty states
Micro-interactions

The specified technology stack is based on the project's implementation requirements.

🏗️ Architecture

The application follows a modular, reusable architecture.

KisanRakshak AI
│
├── Landing Page
│
├── Farmer
│   ├── Dashboard
│   ├── Farm Registration
│   ├── Disease Detection
│   ├── Pest Detection
│   ├── Risk Prediction
│   ├── Alerts
│   ├── Advisories
│   └── Farm History
│
├── Expert
│   ├── Validation
│   ├── Comments
│   └── Laboratory Referral
│
├── Extension Worker / Admin
│   ├── Regional Dashboard
│   ├── Disease Monitoring
│   ├── Pest Monitoring
│   ├── Hotspots
│   └── Analytics
│
└── Shared Intelligence
    ├── Computer Vision
    ├── Pest Analysis
    ├── Weather Intelligence
    ├── Risk Engine
    ├── GIS
    └── Historical Analysis
🧩 Reusable Component Architecture

The application is designed around reusable components such as:

Navbar
Sidebar
DashboardLayout
MetricCard
AlertCard
DiseaseCard
PestCard
ScanCard
AdvisoryCard
NotificationItem
RiskBadge
StatusBadge
UploadZone
ChartCard
MapMarker
DataTable
Timeline
SectionHeader
EmptyState
LoadingState
ErrorState

Repeated UI elements are generated from structured data using methods such as:

.map()
.filter()
.reduce()

This keeps the interface maintainable and avoids duplicated JSX.

📱 Responsive Design

The application is designed for:

📱 360px
📱 390px
📱 768px
💻 1024px
🖥️ 1440px+
Desktop
Full sidebar
Multi-column dashboard
Detailed charts
Large map
Tablet
Collapsible navigation
Reduced columns
Mobile
Compact navigation
Touch-friendly controls
Full-width cards
Mobile camera/image upload
Responsive charts
Responsive map

The application is designed without horizontal scrolling.

♿ Accessibility

The platform follows accessibility-oriented UI practices:

Semantic HTML
Keyboard navigation
Proper form labels
Focus states
ARIA attributes where required
Accessible forms
Good contrast
Accessible error messages
Text labels for risk/status




🔄 Application States

Major features include dedicated:

Loading States
Skeletons
Progress indicators
AI processing animations
Empty States
No scans
No alerts
No hotspots
No history
Error States
Invalid image
Upload failure
API error
Network error
Low-confidence AI result
Success States
Farm registered
Scan completed
Advisory generated
Expert validation completed




🔐 Roles & Security Architecture

The application architecture is prepared for role-based access.

Supported roles:

Farmer
Extension Worker
Expert
Admin

The architecture is designed so authentication and role-based authorization can be integrated with future backend services.

🔌 Future API Integration

The current architecture can replace mock data with real APIs in the future.

Interfaces/types are prepared for:

Authentication
Farmers
Farms
Crops
Disease detection
Pest detection
Weather
Risk prediction
Alerts
Expert validation
Map/hotspot data

API keys and secrets should be managed using environment variables and never exposed in the frontend.

⚡ Performance

Performance considerations include:

Lazy loading
Stable React keys
Efficient component rendering
Optimized large lists
Responsive assets
Efficient chart rendering
Efficient map rendering
Memoization where useful




🎨 Design Philosophy

KisanRakshak AI intentionally avoids the typical "AI-generated dashboard" aesthetic.

Avoided
Generic blue/purple AI gradients
Neon interfaces
Excessive glassmorphism
Giant rounded cards
Excessive shadows
Random gradient blobs
Excessive glowing effects
Fake statistics
Generic SaaS dashboard templates
Preferred
Premium typography
Natural agricultural visual language
Warm white backgrounds
Deep agricultural greens
Charcoal typography
Thin borders
Restrained shadows
Editorial hierarchy
Subtle texture
Precise alignment
Small micro-interactions
Professional information density

The intended visual direction is premium, calm, professional, and agriculture-focused.

🧪 Example User Journey
Step 1 — Register Farm

The farmer enters crop, variety, location, sowing date, crop stage, and other farm information.

Step 2 — Upload Image

The farmer captures or uploads a crop-leaf image.

Step 3 — AI Analysis

The system analyzes the image and generates a potential disease prediction.

Step 4 — Combine Context

The platform considers:

Weather
Crop stage
Farm location
Historical data
Pest information
Step 5 — Calculate Risk

The system generates a risk level and forecast.

Step 6 — Expert Validation

If confidence is low or verification is needed, the case can be forwarded for expert or laboratory review.

Step 7 — Advisory

The farmer receives actionable decision-support information.

Step 8 — Follow-up

The farmer can continue monitoring the crop and compare future scans.

🌾 Why KisanRakshak AI?

Traditional crop-disease detection:

Image → Disease Name

KisanRakshak AI:

Image
  +
Pest Data
  +
Weather
  +
Crop Stage
  +
Location
  +
Historical Data
  +
Expert Validation
        ↓
Disease / Pest Intelligence
        ↓
Risk Prediction
        ↓
Hotspot Monitoring
        ↓
Actionable Advisory
        ↓
Follow-up Monitoring

This creates a more complete agricultural intelligence workflow.

🏆 Smart India Hackathon

Problem Statement: SIH 26131

Title:

Early detection and management of crop diseases and pest infestations

Solution:

KisanRakshak AI — an AI-powered agricultural intelligence platform for early crop-health detection, risk prediction, pest monitoring, expert validation, and actionable advisories.

📂 Suggested Project Structure
kisanrakshak-ai/
│
├── public/
│   ├── images/
│   └── assets/
│
├── src/
│   ├── components/
│   │   ├── ui/
│   │   ├── dashboard/
│   │   ├── maps/
│   │   ├── charts/
│   │   └── forms/
│   │
│   ├── pages/
│   │   ├── Landing/
│   │   ├── FarmerDashboard/
│   │   ├── CropRegistration/
│   │   ├── DiseaseDetection/
│   │   ├── PestDetection/
│   │   ├── RiskPrediction/
│   │   ├── Hotspots/
│   │   ├── ExpertValidation/
│   │   ├── Alerts/
│   │   ├── FarmHistory/
│   │   └── AdminDashboard/
│   │
│   ├── data/
│   ├── hooks/
│   ├── types/
│   ├── utils/
│   ├── services/
│   ├── i18n/
│   ├── layouts/
│   └── config/
│
├── .env.example
├── package.json
├── tsconfig.json
├── tailwind.config.*
└── README.md
🚀 Getting Started
1. Clone the repository
git clone https://github.com/your-username/kisanrakshak-ai.git
cd kisanrakshak-ai
2. Install dependencies
npm install
3. Configure environment variables

Create a .env file based on .env.example.

VITE_API_BASE_URL=
VITE_MAP_API_KEY=
VITE_WEATHER_API_KEY=

Never commit real API keys or secrets to GitHub.

4. Start the development server
npm run dev
5. Build for production
npm run build
🔮 Future Scope

Potential future integrations include:

Real-time disease detection models
Mobile/edge AI inference
Satellite imagery
IoT agricultural sensors
Automated pest-trap image analysis
Regional outbreak forecasting
Advanced time-series models
Government agricultural APIs
Real expert networks
Laboratory integration
Offline-first crop diagnosis
Expanded regional-language support
🌍 Impact

KisanRakshak AI aims to help:

👨‍🌾 Farmers

Detect potential crop problems earlier and receive practical decision-support information.

🧑‍🔬 Agricultural Experts

Review uncertain AI predictions and provide validation.

🏢 Extension Workers

Monitor agricultural conditions across multiple farms and regions.

🏛️ Administrators

Understand regional disease and pest trends through aggregated monitoring and hotspot intelligence.

⚠️ Disclaimer

KisanRakshak AI is intended as an agricultural decision-support platform.

AI predictions may be uncertain or incorrect. Users should not treat AI output as a guaranteed diagnosis. Low-confidence cases should be reviewed by qualified agricultural experts or laboratories where appropriate.

🤝 Contributing

Contributions are welcome.

Fork the repository
Create a feature branch
git checkout -b feature/your-feature
Commit your changes
git commit -m "Add your feature"
Push the branch
git push origin feature/your-feature
Open a Pull Request
📜 License

This project is intended for educational, research, and hackathon purposes.

Add your preferred open-source license here if the repository is released publicly.

👨‍💻 Project

KisanRakshak AI

Smart India Hackathon — SIH 26131

Detect Early. Act Smart. Save Crops. 🌾
