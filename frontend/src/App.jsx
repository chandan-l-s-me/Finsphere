import { Routes, Route } from 'react-router-dom'
import Home from './pages/Home'

import Dashboard from './pages/Dashboard'
import Upload from './pages/Upload'
import Performance from './pages/Performance'
import Report from './pages/Report'
import Navbar from './components/Navbar'
import GoalPlanner from './pages/GoalPlanner'

function App() {
  return (
    <>
      <Navbar />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/upload" element={<Upload />} />
        <Route path="/performance" element={<Performance />} />
        <Route path="/report" element={<Report />} />
        <Route path="/goal-planner" element={<GoalPlanner />} />


      </Routes>
    </>
  )
}

export default App
