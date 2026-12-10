export type Device = 'web' | 'mobile'
export type Theme = 'light' | 'dark'

export interface ScreenState {
  id: string
  label: string
  /** Which sizes exist for this state. A few are phone only or wide-screen only. */
  views: Device[]
}
export interface Screen {
  id: string
  name: string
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
}
