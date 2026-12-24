import type { FirebaseOptions } from 'firebase/app'
import { Stats, type Send } from './stats'

/** The web app's config, from `firebase apps:sdkconfig WEB`. It is public, not a secret. */
const CONFIG: FirebaseOptions = {
  apiKey: 'AIzaSyD5LmRo29IRe6w9iXTAsnsCsmQdXhXklnY',
  authDomain: 'toastparty-a2640.firebaseapp.com',
  projectId: 'toastparty-a2640',
  storageBucket: 'toastparty-a2640.firebasestorage.app',
  messagingSenderId: '822614753540',
  appId: '1:822614753540:web:bcfc62672459a3dc101051',
  measurementId: 'G-KYDTZDR82P',
}

async function connect(config: FirebaseOptions): Promise<Send> {
  const [{ initializeApp }, { initializeAnalytics, isSupported, logEvent, setConsent }] = await Promise.all([import('firebase/app'), import('firebase/analytics')])
  if (!(await isSupported())) return () => {}
  // Counting plays, not people: nothing for advertising.
  setConsent({ ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' })
  const analytics = initializeAnalytics(initializeApp(config), { config: { allow_google_signals: false, allow_ad_personalization_signals: false } })
  return (event, about) => logEvent(analytics, event, about)
}

// Only the built game reports. While developing, events are in the console instead (at the verbose level).
const line = import.meta.env.PROD ? connect(CONFIG) : null
const send: Send = (event, about) => {
  if (import.meta.env.DEV) console.debug('[stats]', event, about)
  // Offline or blocked: the game goes on without it.
  line?.then((go) => go(event, about)).catch(() => {})
}

let store: Storage | null = null
try { store = localStorage } catch { /* private mode */ }

export const stats = new Stats(send, () => performance.now(), store)
document.addEventListener('visibilitychange', () => document.visibilityState === 'hidden' ? stats.hidden() : stats.visible())
