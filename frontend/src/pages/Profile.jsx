import React, { useState } from 'react'

function Profile() {
  const storedUser = JSON.parse(localStorage.getItem('user'))
  const [name, setName] = useState(storedUser?.name || '')
  const [email, setEmail] = useState(storedUser?.email || '')

  const handleUpdate = () => {
    localStorage.setItem('user', JSON.stringify({ name, email }))
    alert('Profile updated!')
  }

  return (
    <div style={{ padding: '50px', textAlign: 'center' }}>
      <h1>Profile</h1>
      <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Name" />
      <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" />
      <button onClick={handleUpdate}>Update Profile</button>
    </div>
  )
}

export default Profile
