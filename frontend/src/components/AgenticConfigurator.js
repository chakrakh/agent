export default {
  name: 'AgenticConfigurator',
  template: `
    <div class="min-h-screen bg-gray-50 p-8">
      <div class="max-w-4xl mx-auto bg-white rounded-lg shadow-md p-8">
        <h1 class="text-3xl font-bold text-center text-indigo-600 mb-8">
          🤖 Agentic Drone Configurator
        </h1>
        
        <div class="mb-6">
          <h2 class="text-xl font-semibold mb-4">Configure Your Drone</h2>
          <form @submit.prevent="configureDrone" class="space-y-4">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-gray-700">Drone Type</label>
                <select v-model="config.drone_type" class="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2">
                  <option value="racing">Racing Drone</option>
                  <option value="cinematic">Cinematic Drone</option>
                  <option value="photography">Photography Drone</option>
                </select>
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-700">Budget ($)</label>
                <input v-model.number="config.budget" type="number" class="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2" placeholder="1000">
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-700">Flight Time (min)</label>
                <input v-model.number="config.flight_time" type="number" class="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2" placeholder="15">
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-700">Weight Limit (kg)</label>
                <input v-model.number="config.weight_limit" type="number" step="0.1" class="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2" placeholder="2.5">
              </div>
            </div>
            
            <button 
              type="submit" 
              :disabled="loading"
              class="w-full bg-indigo-600 text-white py-3 px-4 rounded-md hover:bg-indigo-700 disabled:opacity-50 transition-colors"
            >
              <span v-if="loading">🤖 AI Agents Working...</span>
              <span v-else>🚀 Deploy AI Agents</span>
            </button>
          </form>
        </div>

        <div v-if="loading" class="text-center py-8">
          <div class="animate-pulse">
            <div class="text-4xl mb-4">🤖</div>
            <p class="text-gray-600">AI agents are searching for components...</p>
            <div class="mt-4 grid grid-cols-3 gap-4">
              <div class="text-center">
                <div class="text-2xl">🕸️</div>
                <p class="text-sm">Crawling</p>
              </div>
              <div class="text-center">
                <div class="text-2xl">🔍</div>
                <p class="text-sm">Verifying</p>
              </div>
              <div class="text-center">
                <div class="text-2xl">🧠</div>
                <p class="text-sm">AI Analysis</p>
              </div>
            </div>
          </div>
        </div>

        <div v-if="results && results.configurations" class="mt-8">
          <h3 class="text-xl font-semibold mb-4">Configuration Results</h3>
          <div class="space-y-6">
            <div v-for="configObj in results.configurations" :key="configObj.id" class="border rounded-lg p-6 hover:shadow-md transition-shadow">
              <div class="flex justify-between items-start mb-4">
                <div>
                  <h4 class="text-lg font-semibold">{{ configObj.name }}</h4>
                  <p class="text-gray-600">{{ configObj.description }}</p>
                </div>
                <div class="text-right">
                  <div class="text-2xl font-bold text-green-600">${{ configObj.total_price }}</div>
                  <div class="text-sm text-gray-500">Total</div>
                </div>
              </div>
              
              <div class="grid grid-cols-3 gap-4 mb-4">
                <div class="text-center">
                  <div class="font-semibold">{{ configObj.overall_score }}/10</div>
                  <div class="text-xs text-gray-500">Overall</div>
                </div>
                <div class="text-center">
                  <div class="font-semibold">{{ configObj.performance_score }}/10</div>
                  <div class="text-xs text-gray-500">Performance</div>
                </div>
                <div class="text-center">
                  <div class="font-semibold">{{ configObj.estimated_flight_time }}min</div>
                  <div class="text-xs text-gray-500">Flight Time</div>
                </div>
              </div>

              <div class="mt-4">
                <h5 class="font-medium mb-2">Components:</h5>
                <div class="space-y-2">
                  <div v-for="component in configObj.components" :key="component.component_hash" class="flex justify-between items-center py-2 border-b">
                    <div>
                      <span class="font-medium">{{ component.name }}</span>
                      <span class="text-sm text-gray-500 ml-2">({{ component.type }})</span>
                    </div>
                    <div class="text-right">
                      <div class="text-green-600 font-semibold">${{ component.price }}</div>
                      <a :href="component.source_url" target="_blank" class="text-xs text-blue-500 hover:underline">
                        Buy on {{ component.source_website }}
                      </a>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div v-if="error" class="mt-4 p-4 bg-red-50 border border-red-200 rounded-md">
          <p class="text-red-600">{{ error }}</p>
          <button @click="retryConfiguration" class="mt-2 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition-colors">
            Retry
          </button>
        </div>
      </div>
    </div>
  `,

  data() {
    return {
      loading: false,
      error: null,
      results: null,
      config: {
        name: "My Custom Drone",
        drone_type: "racing",
        budget: 1000,
        flight_time: 15,
        weight_limit: 2.5,
        max_speed: 80,
        experience_level: "intermediate",
        environment: "outdoor",
        special_requirements: ""
      }
    }
  },

  methods: {
    async configureDrone() {
      this.loading = true
      this.error = null
      this.results = null

      try {
        const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'
        const response = await fetch(apiUrl + '/drones/configure', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(this.config)
        })

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'Configuration failed')
        }

        this.results = data
        console.log('Agentic Results:', data)

      } catch (err) {
        this.error = err.message
        console.error('Configuration error:', err)
      } finally {
        this.loading = false
      }
    },

    saveConfiguration(config) {
      const savedConfigs = JSON.parse(localStorage.getItem('savedDroneConfigs') || '[]')
      savedConfigs.push({
        ...config,
        savedAt: new Date().toISOString()
      })
      localStorage.setItem('savedDroneConfigs', JSON.stringify(savedConfigs))
      alert('Configuration saved!')
    },

    shareConfiguration(config) {
      const configUrl = window.location.origin + '?config=' + btoa(JSON.stringify(config))
      navigator.clipboard.writeText(configUrl)
      alert('Configuration link copied to clipboard!')
    },

    retryConfiguration() {
      this.error = null
      this.configureDrone()
    }
  },

  mounted() {
    console.log('Agentic Drone Configurator Loaded')
  }
}
