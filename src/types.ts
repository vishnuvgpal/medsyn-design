export type Theme = 'light' | 'dark'

/** One of the two sizes or platforms a state can be viewed in. */
export interface DeviceOption {
  id: string
  label: string
  /** wide = desktop screenshot, phone = phone frame */
  kind: 'wide' | 'phone'
  /** width / height of the image */
  ratio: number
}
export interface ScreenState {
  id: string
  label: string
  /** Which devices exist for this state. A few are drawn for one only. */
  views: string[]
}
export interface Screen {
  id: string
  name: string
  /** Set when the screen is designed but its backend is not built. */
  tag?: string
  states: ScreenState[]
}
export interface ScreenGroup {
  name: string
  screens: Screen[]
}
export interface FlatState extends ScreenState {
  screenId: string
  screenName: string
  group: string
  tag?: string
}
