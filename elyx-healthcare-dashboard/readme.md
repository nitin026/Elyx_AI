# Elyx Life Healthcare Dashboard

A comprehensive healthcare dashboard built for demonstrating an 8-month patient health journey. This application showcases AI-powered healthcare conversations, progress tracking, and health metrics visualization for a patient named Ananya Mehta.

## 🏗️ Project Overview

This is a full-stack Next.js application that provides three main views:
- **Chat Viewer**: WhatsApp-style interface showing conversations between patient and care team
- **Timeline View**: Horizontal timeline displaying 8 months of health progress cards
- **Dashboard**: Interactive charts showing key health metrics and improvements

## 🎯 Features Implemented

### Core Functionality
- ✅ **Multi-view Navigation**: Sidebar navigation between Dashboard, Chat, and Timeline
- ✅ **Real-time Chat Interface**: Message parsing, bubble styling, attachment handling
- ✅ **Interactive Timeline**: Monthly progress cards with metrics and trend indicators
- ✅ **Health Analytics Dashboard**: 5 key health metric charts with Recharts
- ✅ **API Integration Layer**: Robust error handling with fallback to sample data
- ✅ **Loading States**: Skeleton components and smooth animations throughout
- ✅ **Responsive Design**: Mobile-first approach with professional medical styling

### Health Metrics Tracked
- **HbA1c Progress**: 6.1% → 5.8% → target <5.6%
- **HRV Improvement**: Recovery capacity trending upward
- **Sleep Latency**: Improvement from 30+ to <20 minutes
- **Medication Adherence**: Monthly percentage tracking
- **Migraine Frequency**: Decreasing trend over 8 months

## 📁 File Structure & Descriptions

### Core Application Files
\`\`\`
app/
├── layout.tsx          # Root layout with Inter font and healthcare theme
├── page.tsx           # Main dashboard with health metrics and charts
├── chat/page.tsx      # Chat viewer page with message interface
├── timeline/page.tsx  # Timeline view with monthly progress cards
└── globals.css        # Global styles with healthcare color scheme
\`\`\`

### Components
\`\`\`
components/
├── navigation-sidebar.tsx    # Left sidebar with 3-tab navigation and patient info
├── chat-viewer.tsx          # WhatsApp-style chat interface with message parsing
├── chat-bubble.tsx          # Individual message bubbles with role-based styling
├── timeline-view.tsx        # Horizontal scrollable timeline container
├── month-card.tsx           # Individual month progress cards with metrics
├── dashboard-overview.tsx   # Main dashboard with summary cards and charts
├── metric-chart.tsx         # Reusable chart component using Recharts
├── api-status.tsx          # API connection status indicator (disabled for demo)
├── loading-skeleton.tsx    # Skeleton loading components for better UX
└── empty-state.tsx         # Empty state components with actionable buttons
\`\`\`

### Data & Logic Layer
\`\`\`
lib/
├── types.ts           # TypeScript interfaces for all data structures
├── api.ts            # API integration layer with sample data fallback
└── constants.ts      # Application constants and configuration
\`\`\`

### Custom Hooks
\`\`\`
hooks/
└── use-api.ts        # React hooks for API state management (disabled for demo)
\`\`\`

## 🎨 Design System

### Color Palette
- **Primary**: Soft medical blues (#3B82F6, #1E40AF)
- **Success**: Healthcare greens (#10B981, #059669)
- **Warning**: Attention yellows (#F59E0B, #D97706)
- **Neutrals**: Warm grays (#6B7280, #374151, #111827)
- **Background**: Clean whites and light grays

### Typography
- **Font Family**: Inter (medical-grade clean typography)
- **Hierarchy**: Clear size progression from text-sm to text-2xl
- **Line Height**: Relaxed spacing (1.4-1.6) for readability

### Layout Principles
- **Mobile-first**: Responsive design starting from mobile
- **Generous Whitespace**: Minimum 16px spacing between sections
- **Consistent Alignment**: Left-aligned content with centered cards
- **Flexbox Priority**: Used for most layouts over CSS Grid

## 🔧 Technical Implementation

### Frontend Stack
- **Framework**: Next.js 14 with App Router
- **Styling**: Tailwind CSS v4 with custom healthcare theme
- **Charts**: Recharts for interactive health metrics visualization
- **Icons**: Lucide React for consistent iconography
- **TypeScript**: Full type safety throughout the application

### Data Management
- **Sample Data**: Comprehensive 8-month health journey dataset
- **API Layer**: Ready for backend integration with graceful fallbacks
- **State Management**: React hooks with custom API hooks
- **Error Handling**: Robust error boundaries and user feedback

### Key Features Implemented

#### 1. Chat Viewer Component
- **Message Parsing**: Extracts timestamp, sender name, role, and content
- **Bubble Styling**: Blue bubbles (patient) vs gray bubbles (care team)
- **Attachment Handling**: Clickable pills for file attachments
- **Month/Week Selector**: Dropdown navigation for different time periods
- **Auto-scrolling**: Automatically scrolls to latest messages
- **Loading States**: Skeleton loading during data fetch

#### 2. Timeline View Component
- **Horizontal Scrolling**: 8 month cards in scrollable container
- **Progress Indicators**: Color-coded metrics (green/yellow/red)
- **Trend Arrows**: Visual indicators for improving/stable/declining metrics
- **Adherence Bars**: Progress bars showing medication compliance
- **Mood Badges**: Emotional state indicators for each month
- **Interactive Cards**: Click to navigate to specific month's chat

#### 3. Dashboard Component
- **Summary Cards**: Key metrics with trend indicators and targets
- **Interactive Charts**: 5 different chart types using Recharts
- **Hover Tooltips**: Detailed information on chart data points
- **Reference Lines**: Target values and goal indicators
- **Responsive Grid**: Adapts to different screen sizes
- **Loading Skeletons**: Smooth loading experience

#### 4. API Integration Layer
- **Health Check**: Connection status monitoring (disabled for demo)
- **Error Handling**: Graceful degradation to sample data
- **Retry Logic**: Automatic retry for failed requests (when enabled)
- **Type Safety**: Full TypeScript interfaces for all API responses
- **Caching**: Efficient data management and state updates

## 🚀 Getting Started

### Prerequisites
- Node.js 18+ 
- npm or yarn package manager

### Installation
1. Download the project files
2. Install dependencies:
   \`\`\`bash
   npm install
   \`\`\`
3. Run the development server:
   \`\`\`bash
   npm run dev
   \`\`\`
4. Open [http://localhost:3000](http://localhost:3000) in your browser

### Demo Mode
The application currently runs in demo mode with comprehensive sample data showing Ananya's 8-month health journey. All features are fully functional without requiring a backend connection.

## 🔌 Backend Integration

### API Endpoints (Ready for Integration)
\`\`\`
GET /health                    # Health check endpoint
GET /generate_week?month=1&week=1  # Chat messages for specific week
GET /get_summary/{month}       # Monthly summary data for timeline
GET /get_dashboard_data        # Dashboard metrics and chart data
\`\`\`

### Connecting Your Backend
1. Uncomment the API health check logic in `lib/api.ts`
2. Uncomment the health check hook in `hooks/use-api.ts`
3. Update the `BASE_URL` in `lib/api.ts` to your backend URL
4. The application will automatically switch from sample data to live API data

## 📊 Sample Data Structure

The application includes realistic sample data covering:
- **8 months of health progression** (Feb 2025 - Sep 2025)
- **150+ chat messages** across different weeks and months
- **5 key health metrics** with monthly data points
- **Medication adherence tracking** with realistic percentages
- **Mood and wellness indicators** for each month
- **Care team interactions** with different roles (doctors, nurses, coordinators)

## 🎯 Key Achievements

### User Experience
- **Smooth Loading**: Skeleton components prevent layout shifts
- **Error Resilience**: Graceful handling of API failures
- **Responsive Design**: Works seamlessly on mobile and desktop
- **Professional Styling**: Medical-grade interface with healthcare color scheme
- **Interactive Elements**: Hover effects, smooth transitions, and clear feedback

### Code Quality
- **TypeScript**: Full type safety with comprehensive interfaces
- **Component Architecture**: Reusable, modular components
- **Clean Code**: Well-organized file structure and naming conventions
- **Error Handling**: Comprehensive error boundaries and user feedback
- **Performance**: Optimized loading and rendering patterns

### Healthcare-Specific Features
- **Medical Data Visualization**: Charts specifically designed for health metrics
- **Patient Journey Tracking**: Timeline view showing progression over time
- **Care Team Communication**: Multi-role chat interface
- **Adherence Monitoring**: Medication compliance tracking
- **Outcome Measurement**: Clear before/after health improvements

## 🔮 Future Enhancements

### Planned Features
- **Real-time Notifications**: Push notifications for new messages
- **Export Functionality**: PDF reports of health progress
- **Advanced Filtering**: Filter chats by care team member or topic
- **Data Insights**: AI-powered health trend analysis
- **Mobile App**: React Native version for mobile devices

### Technical Improvements
- **Offline Support**: Service worker for offline functionality
- **Advanced Caching**: Redis integration for better performance
- **Authentication**: User login and role-based access control
- **Database Integration**: PostgreSQL for persistent data storage
- **Real-time Updates**: WebSocket integration for live chat

## 📝 Development Notes

### Architecture Decisions
- **Next.js App Router**: Chosen for better performance and developer experience
- **Tailwind CSS**: Rapid styling with consistent design system
- **Recharts**: Healthcare-appropriate chart library with good customization
- **Component Composition**: Modular design for maintainability and reusability

### Performance Optimizations
- **Lazy Loading**: Components load only when needed
- **Skeleton Loading**: Prevents layout shifts during data loading
- **Efficient Re-renders**: Optimized React hooks and state management
- **Image Optimization**: Next.js automatic image optimization

### Accessibility Features
- **Semantic HTML**: Proper heading hierarchy and landmark elements
- **ARIA Labels**: Screen reader support for interactive elements
- **Keyboard Navigation**: Full keyboard accessibility
- **Color Contrast**: WCAG AA compliant color combinations
- **Focus Management**: Clear focus indicators and logical tab order

---

**Built with ❤️ for healthcare innovation**

*This project demonstrates the power of modern web technologies in creating intuitive, professional healthcare interfaces that can improve patient outcomes through better data visualization and communication tools.*
