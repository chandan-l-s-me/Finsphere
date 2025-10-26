import React, { useState } from 'react'
import { finsphereAPI } from '../utils/api'

function Simulator() {
  const [futureIncome, setFutureIncome] = useState(0)
  const [reduceExpense, setReduceExpense] = useState(0)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const runSimulation = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await finsphereAPI.simulate({
        future_income: Number(futureIncome),
        reduce_expense: Number(reduceExpense),
      })
      setResult(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.message ||
        "An error occurred during simulation."
      )
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2>What-If Simulator</h2>
      <label>
        Future Income: 
        <input
          type="number"
          value={futureIncome}
          onChange={e => setFutureIncome(e.target.value)}
          min="0"
        />
      </label>
      <label>
        Reduce Expense: 
        <input
          type="number"
          value={reduceExpense}
          onChange={e => setReduceExpense(e.target.value)}
          min="0"
        />
      </label>
      <button onClick={runSimulation} disabled={loading}>
        {loading ? "Simulating..." : "Simulate!"}
      </button>

      {error && (
        <div style={{ color: 'red', margin: '16px 0' }}>
          Error: {error}
        </div>
      )}

      {result && (
        <div style={{ margin: '20px 0' }}>
          <h3>Projected Result</h3>
          <p><b>FairScore:</b> {result.credit_score?.fair_score}</p>
          <p><b>Net Savings:</b> ₹{result.analysis?.net_savings}</p>
        </div>
      )}
    </div>
  )
}

export default Simulator
