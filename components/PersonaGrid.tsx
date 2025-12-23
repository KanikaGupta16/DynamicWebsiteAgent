'use client'

import { SiteAnalysis } from '@/types'
import PersonaCard from './PersonaCard'

interface PersonaGridProps {
  analysis: SiteAnalysis
  originalUrl?: string | null
}

export default function PersonaGrid({ analysis, originalUrl }: PersonaGridProps) {
  return (
    <div className="space-y-8">
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h2 className="text-2xl font-bold mb-4">Analysis Results</h2>
        <div className="space-y-4">
          <div>
            <h3 className="font-semibold text-lg mb-2">Business Model</h3>
            <p className="text-gray-700">{analysis.business_model}</p>
          </div>
          <div>
            <h3 className="font-semibold text-lg mb-2">Target Audience</h3>
            <p className="text-gray-700">{analysis.target_audience_summary}</p>
          </div>
        </div>
      </div>

      <div>
        <h2 className="text-3xl font-bold mb-6">Persona Buckets</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {analysis.buckets.map((persona, index) => (
            <PersonaCard
              key={index}
              persona={persona}
              index={index}
              screenshotPath={analysis.screenshot_path}
              originalUrl={originalUrl}
            />
          ))}
        </div>
      </div>
    </div>
  )
}

