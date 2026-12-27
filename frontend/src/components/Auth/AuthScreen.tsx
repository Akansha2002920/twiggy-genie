
import { useState } from 'react'
import { ChefHat, Eye, EyeOff, Leaf, Mail, Lock, MapPin, User, Sparkles } from 'lucide-react'
import './AuthScreen.css'

type AuthScreenProps = {
  onSuccess: (token: string, user: any) => void
}

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000'

export default function AuthScreen({ onSuccess }: AuthScreenProps) {
  const [mode, setMode] = useState<'login' | 'signup'>('login')
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    address: '',
    city: 'Delhi',
    diet: 'veg',
    default_budget: '500',
    allergens: [] as string[],
  })

  function update(field: string, value: string) {
    setForm(previous => ({ ...previous, [field]: value }))
  }

  function toggleAllergen(value: string) {
    setForm(previous => ({
      ...previous,
      allergens: previous.allergens.includes(value)
        ? previous.allergens.filter(item => item !== value)
        : [...previous.allergens, value],
    }))
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setLoading(true)

    try {
      const endpoint = mode === 'login' ? 'login' : 'signup'
      const payload = mode === 'login'
        ? { email: form.email, password: form.password }
        : {
            full_name: form.full_name,
            email: form.email,
            password: form.password,
            address: form.address,
            city: form.city,
            diet: form.diet,
            allergens: form.allergens,
            default_budget: Number(form.default_budget) || 500,
          }

      const response = await fetch(`${BACKEND_URL}/api/auth/${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })

      const data = await response.json()

      if (!response.ok) {
        const detail = data.detail
        throw new Error(
          Array.isArray(detail)
            ? detail.map((item: any) => item.msg).join(', ')
            : detail || 'Authentication failed.'
        )
      }

      onSuccess(data.access_token, data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to connect to the server.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-visual">
        <div className="auth-brand">
          <div className="auth-brand-icon"><ChefHat size={27} /></div>
          <div>
            <h1>Twiggy<span>Genie</span></h1>
            <small>YOUR FOOD COMPANION</small>
          </div>
        </div>

        <div className="auth-hero">
          <span className="auth-tag"><Sparkles size={14} /> YOUR PERSONAL AI FOOD ASSISTANT</span>
          <h2>Good food.<br /><span>Great choices.</span></h2>
          <p>Discover restaurants, explore dishes and order with an AI companion that understands your taste.</p>
          <div className="auth-feature"><Leaf size={18} /> Dietary preferences respected</div>
          <div className="auth-feature"><MapPin size={18} /> Discover food around your city</div>
          <div className="auth-feature"><Sparkles size={18} /> Powered by Gemini AI</div>
        </div>
        <div className="auth-bottom">A little magic in every meal.</div>
      </section>

      <section className="auth-form-side">
        <form className="auth-card" onSubmit={handleSubmit}>
          <div className="auth-mobile-brand"><ChefHat size={25} /> Twiggy<span>Genie</span></div>

          <div className="auth-heading">
            <span>WELCOME TO TWIGGY GENIE</span>
            <h2>{mode === 'login' ? 'Welcome back!' : 'Create your account'}</h2>
            <p>{mode === 'login' ? 'Sign in to continue your food journey.' : 'A few details to personalize your experience.'}</p>
          </div>

          <div className="auth-tabs">
            <button type="button" className={mode === 'login' ? 'selected' : ''} onClick={() => { setMode('login'); setError('') }}>Sign in</button>
            <button type="button" className={mode === 'signup' ? 'selected' : ''} onClick={() => { setMode('signup'); setError('') }}>Create account</button>
          </div>

          {mode === 'signup' && (
            <>
              <label className="auth-label">Full name</label>
              <div className="auth-input-wrap">
                <User size={17} />
                <input required minLength={2} value={form.full_name} onChange={e => update('full_name', e.target.value)} placeholder="Your name" />
              </div>
            </>
          )}

          <label className="auth-label">Email address</label>
          <div className="auth-input-wrap">
            <Mail size={17} />
            <input required type="email" value={form.email} onChange={e => update('email', e.target.value)} placeholder="you@example.com" />
          </div>

          <label className="auth-label">Password</label>
          <div className="auth-input-wrap">
            <Lock size={17} />
            <input required minLength={8} type={showPassword ? 'text' : 'password'} value={form.password} onChange={e => update('password', e.target.value)} placeholder="At least 8 characters" />
            <button type="button" className="auth-eye" onClick={() => setShowPassword(!showPassword)} aria-label="Toggle password visibility">
              {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
            </button>
          </div>

          {mode === 'signup' && (
            <>
              <label className="auth-label">Delivery address</label>
              <div className="auth-input-wrap">
                <MapPin size={17} />
                <input required minLength={5} value={form.address} onChange={e => update('address', e.target.value)} placeholder="House, street, locality" />
              </div>

              <div className="auth-two-cols">
                <div>
                  <label className="auth-label">City</label>
                  <select value={form.city} onChange={e => update('city', e.target.value)}>
                    {['Delhi', 'Mumbai', 'Bengaluru', 'Hyderabad', 'Chennai', 'Kolkata'].map(city => <option key={city}>{city}</option>)}
                  </select>
                </div>
                <div>
                  <label className="auth-label">Food preference</label>
                  <select value={form.diet} onChange={e => update('diet', e.target.value)}>
                    <option value="veg">Vegetarian</option>
                    <option value="nonveg">Non-vegetarian</option>
                    <option value="jain">Jain</option>
                    <option value="eggetarian">Eggetarian</option>
                  </select>
                </div>
              </div>

              <label className="auth-label">Budget per order (₹)</label>
              <div className="auth-input-wrap">
                <span className="rupee-symbol">₹</span>
                <input type="number" min="1" required value={form.default_budget} onChange={e => update('default_budget', e.target.value)} />
              </div>

              <label className="auth-label">Allergens to avoid</label>
              <div className="auth-allergens">
                {['dairy', 'gluten', 'peanut', 'egg', 'soy', 'shellfish', 'tree_nut'].map(item => (
                  <button type="button" key={item} className={form.allergens.includes(item) ? 'active' : ''} onClick={() => toggleAllergen(item)}>
                    {item.replace('_', ' ')}
                  </button>
                ))}
              </div>
            </>
          )}

          {error && <div className="auth-error">{error}</div>}

          <button className="auth-submit" type="submit" disabled={loading}>
            {loading ? 'Please wait...' : mode === 'login' ? 'Sign in to Twiggy Genie' : 'Create my account'}
          </button>

          <p className="auth-switch">
            {mode === 'login' ? "New to Twiggy Genie? " : 'Already have an account? '}
            <button type="button" onClick={() => { setMode(mode === 'login' ? 'signup' : 'login'); setError('') }}>
              {mode === 'login' ? 'Create an account' : 'Sign in'}
            </button>
          </p>
          <p className="auth-privacy">Your food preferences help us make better recommendations.</p>
        </form>
      </section>
    </main>
  )
}
