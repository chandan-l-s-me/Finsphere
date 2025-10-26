import React, { useState, useEffect } from 'react'
import { finsphereAPI } from '../utils/api'

function GoalPlanner() {
  const [goal, setGoal] = useState({ target_amount: '', target_date: '' })
  const [status, setStatus] = useState(null)
  const [reward, setReward] = useState(false)

  // Function to send goal details to backend
  const handleSetGoal = async () => {
    await finsphereAPI.setGoal(goal)
    fetchStatus()
  }

  // Function to get the status of the goal from backend
  const fetchStatus = async () => {
    const res = await finsphereAPI.getGoalStatus()
    setStatus(res.data)
    if (res.data.completed) setReward(true)
    else setReward(false)
  }

  useEffect(() => {
    fetchStatus()
  }, [])

  return (
    <div>
      <h2>Savings Goal Planner</h2>
      <input
        type="number"
        placeholder="Target Amount"
        value={goal.target_amount}
        onChange={e => setGoal(g => ({ ...g, target_amount: e.target.value }))}
      />
      <input
        type="date"
        placeholder="Target Date"
        value={goal.target_date}
        onChange={e => setGoal(g => ({ ...g, target_date: e.target.value }))}
      />
      <button onClick={handleSetGoal}>Set Goal</button>
      {status && (
        <p>
          Progress: ₹{status.progress?.savings ?? 0} / ₹{status.goal?.target_amount ?? goal.target_amount}
        </p>
      )}
      {reward && (
        <div style={{ color: "green", fontSize: "24px" }}>
          🎉 Goal Achieved – Reward Unlocked!
        </div>
      )}
    </div>
  )
}

export default GoalPlanner
