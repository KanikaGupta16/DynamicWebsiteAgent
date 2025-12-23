'use client'

import { DesignSystem } from '@/types'

interface DesignSystemPreviewProps {
  designSystem: DesignSystem
}

export default function DesignSystemPreview({ designSystem }: DesignSystemPreviewProps) {
  const getFontFamily = (fontStyle: string) => {
    const fontMap: Record<string, string> = {
      'Serif': 'Georgia, serif',
      'Sans-serif': 'Arial, sans-serif',
      'Monospace': 'Courier New, monospace',
      'Rounded Sans': 'SF Rounded, Arial Rounded, sans-serif',
    }
    return fontMap[fontStyle] || 'Arial, sans-serif'
  }

  return (
    <div className="space-y-3 text-sm">
      <div className="flex items-center gap-3">
        <span className="font-medium text-gray-700 w-24">Color:</span>
        <div className="flex items-center gap-2">
          <div
            className="w-8 h-8 rounded border border-gray-300"
            style={{ backgroundColor: designSystem.primary_color }}
          />
          <span className="text-gray-600 font-mono">{designSystem.primary_color}</span>
        </div>
      </div>

      <div className="flex items-center gap-3">
        <span className="font-medium text-gray-700 w-24">Font:</span>
        <span style={{ fontFamily: getFontFamily(designSystem.font_style) }}>
          {designSystem.font_style}
        </span>
      </div>

      <div className="flex items-center gap-3">
        <span className="font-medium text-gray-700 w-24">Layout:</span>
        <span className="text-gray-600">{designSystem.layout_density}</span>
      </div>

      <div className="flex items-center gap-3">
        <span className="font-medium text-gray-700 w-24">Radius:</span>
        <div
          className="w-12 h-12 bg-blue-100 border-2 border-blue-300"
          style={{ borderRadius: designSystem.border_radius }}
        />
        <span className="text-gray-600 font-mono">{designSystem.border_radius}</span>
      </div>
    </div>
  )
}

