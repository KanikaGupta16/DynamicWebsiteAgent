'use client'

import { PersonaBucket } from '@/types'
import DesignSystemPreview from './DesignSystemPreview'

interface PersonaCardProps {
  persona: PersonaBucket
  index: number
  screenshotPath?: string | null
  originalUrl?: string | null
}

export default function PersonaCard({ persona, index, screenshotPath, originalUrl }: PersonaCardProps) {
  const handlePreviewClick = () => {
    if (originalUrl) {
      const previewUrl = `http://localhost:8000/preview?url=${encodeURIComponent(originalUrl)}&persona=${index}`
      window.open(previewUrl, '_blank')
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 border-2 border-gray-200 hover:border-blue-500 transition-colors">
      <div className="mb-4">
        <h2 className="text-2xl font-bold mb-2">{persona.name}</h2>
        <p className="text-gray-600 text-sm mb-2">{persona.description}</p>
        <div className="flex items-center gap-2 text-sm text-gray-500">
          <span className="font-semibold">Likely Referrer:</span>
          <span>{persona.likely_referrer}</span>
        </div>
      </div>

      <div className="mb-4">
        <h3 className="font-semibold mb-2">Design System</h3>
        <DesignSystemPreview designSystem={persona.design_system} />
      </div>

      <div className="mb-4">
        <h3 className="font-semibold mb-2">Copy Tweaks</h3>
        <div className="space-y-2">
          {Object.entries(persona.copy_tweaks).map(([key, value]) => (
            <div key={key} className="text-sm">
              <span className="font-medium text-gray-700">{key}:</span>{' '}
              <span className="text-gray-600">{value}</span>
            </div>
          ))}
        </div>
      </div>

      {screenshotPath && (
        <div className="mt-4">
          <h3 className="font-semibold mb-2">Website Screenshot</h3>
          <img
            src={`http://localhost:8000${screenshotPath}`}
            alt={`Screenshot for ${persona.name}`}
            className="w-full rounded-lg border border-gray-200"
            onClick={(e) => e.stopPropagation()}
          />
        </div>
      )}

      {originalUrl && (
        <div className="mt-4 pt-4 border-t border-gray-200">
          <button
            onClick={(e) => {
              e.stopPropagation()
              handlePreviewClick()
            }}
            className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-semibold"
          >
            View Persona-Specific Website →
          </button>
          <p className="text-xs text-gray-500 mt-2 text-center">
            Opens in a new tab
          </p>
        </div>
      )}
    </div>
  )
}

