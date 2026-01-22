import { useMemo } from 'react'
import './Chart.css'

function Chart({ data }) {
  const maxValue = useMemo(() => {
    const max = Math.max(
      ...data.map(d => Math.max(d.active_users, d.new_users)),
      1
    )
    return max
  }, [data])

  const getBarHeight = (value) => {
    if (value === 0) return 0
    const percentage = (value / maxValue) * 100
    return Math.max(percentage, 5) // Minimum 5% so small values are visible
  }

  return (
    <div className="chart-container">
      <div className="chart-wrapper">
        <div className="y-axis">
          <span>{maxValue}</span>
          <span>{Math.round(maxValue / 2)}</span>
          <span>0</span>
        </div>
        <div className="chart-area">
          {data.map((item, index) => (
            <div key={index} className="bar-group">
              <div className="bars-wrapper">
                <div
                  className="bar blue"
                  style={{ height: `${getBarHeight(item.active_users)}%` }}
                >
                  {item.active_users > 0 && (
                    <span className="bar-value">{item.active_users}</span>
                  )}
                </div>
                <div
                  className="bar orange"
                  style={{ height: `${getBarHeight(item.new_users)}%` }}
                >
                  {item.new_users > 0 && (
                    <span className="bar-value">{item.new_users}</span>
                  )}
                </div>
              </div>
              <div className="x-label">{item.display_date}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default Chart
