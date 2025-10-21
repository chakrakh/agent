// frontend/src/services/api.js
export class DroneAPI {
  constructor() {
    this.baseURL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'
  }

  async configureDrone(config) {
    const response = await fetch(`${this.baseURL}/drones/configure`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(config),
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    return await response.json()
  }

  async submitFeedback(configId, rating, comments) {
    const response = await fetch(`${this.baseURL}/drones/feedback`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        config_id: configId,
        rating: rating,
        comments: comments,
        timestamp: new Date().toISOString()
      }),
    })

    return await response.json()
  }

  async getCachedComponents(componentType = null, limit = 20) {
    let url = `${this.baseURL}/drones/components?limit=${limit}`
    if (componentType) {
      url += `&component_type=${componentType}`
    }

    const response = await fetch(url)
    return await response.json()
  }
}

export const droneAPI = new DroneAPI()
