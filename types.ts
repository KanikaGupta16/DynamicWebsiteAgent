export interface DesignSystem {
  primary_color: string
  font_style: string
  layout_density: string
  border_radius: string
}

export interface PersonaBucket {
  name: string
  description: string
  likely_referrer: string
  design_system: DesignSystem
  copy_tweaks: Record<string, string>
  generated_html?: string | null
}

export interface SiteAnalysis {
  business_model: string
  target_audience_summary: string
  buckets: PersonaBucket[]
  screenshot_path?: string | null
}

