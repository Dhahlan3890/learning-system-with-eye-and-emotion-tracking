'use client'

import { useState } from 'react'
import RoleSelection from '@/components/RoleSelection'
import TeacherDashboard from '@/components/TeacherDashboard'
import StudentDashboard from '@/components/StudentDashboard'
import WelcomeScreen from '@/components/WelcomeScreen'

export type SessionData = {
  id: string
  learnerName: string
  startTime: Date
  endTime?: Date
  engagement: {
    active: number
    passive: number
    distracted: number
  }
  gazeTracking: {
    focused: number
    unfocused: number
  }
  notes: string
  duration: number
}

type UserRole = 'teacher' | 'student' | null

export default function Home() {
  const [userRole, setUserRole] = useState<UserRole>(null)
  const [userName, setUserName] = useState('')
  const [showNameInput, setShowNameInput] = useState(false)
  const [selectedRole, setSelectedRole] = useState<'teacher' | 'student' | null>(null)

  const handleRoleSelection = (role: 'teacher' | 'student') => {
    setSelectedRole(role)
    setShowNameInput(true)
  }

  const handleNameSubmit = (name: string) => {
    setUserName(name)
    setUserRole(selectedRole)
    setShowNameInput(false)
  }

  const handleBack = () => {
    setUserRole(null)
    setUserName('')
    setSelectedRole(null)
  }

  if (showNameInput && selectedRole) {
    return (
      <WelcomeScreen 
        onStartSession={handleNameSubmit}
      />
    )
  }

  if (userRole === 'teacher' && userName) {
    return <TeacherDashboard teacherName={userName} onBack={handleBack} />
  }

  if (userRole === 'student' && userName) {
    return <StudentDashboard studentName={userName} onBack={handleBack} />
  }

  return <RoleSelection onSelectRole={handleRoleSelection} />
}
