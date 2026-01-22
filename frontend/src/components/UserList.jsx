import './UserList.css'

function UserList({ users }) {
  if (!users || users.length === 0) {
    return (
      <div className="user-list-section">
        <h2>Users Active 4+ Days in Last 7 Days</h2>
        <div className="no-users">
          <p>No users found with 4+ days of activity in the last 7 days</p>
        </div>
      </div>
    )
  }

  return (
    <div className="user-list-section">
      <h2>Users Active 4+ Days in Last 7 Days</h2>
      <div className="user-list">
        {users.map((user, index) => (
          <div key={index} className="user-item">
            <span className="user-avatar">
              {user.charAt(0).toUpperCase()}
            </span>
            <span className="user-name">{user}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

export default UserList
