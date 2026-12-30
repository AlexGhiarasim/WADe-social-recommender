import { useEffect, useState } from 'react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'

function splitInput(value) {
  return value
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean)
}

function App() {
  const [skillsInput, setSkillsInput] = useState('')
  const [countryInput, setCountryInput] = useState('')
  const [hobbiesInput, setHobbiesInput] = useState('')
  const [aversionsInput, setAversionsInput] = useState('')
  const [availableSkills, setAvailableSkills] = useState([])
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch(`${API_URL}/skills`)
      .then((res) => res.json())
      .then((data) => setAvailableSkills(data))
      .catch(() => {})
  }, [])

  async function handleSearch(e) {
    e.preventDefault()
    setLoading(true)
    setError('')

    const params = new URLSearchParams()
    splitInput(skillsInput).forEach((s) => params.append('skill', s))
    splitInput(countryInput).forEach((c) => params.append('country', c))
    splitInput(hobbiesInput).forEach((h) => params.append('hobby', h))
    splitInput(aversionsInput).forEach((a) => params.append('aversion', a))

    try {
      const res = await fetch(`${API_URL}/recommendations?${params.toString()}`)
      if (!res.ok) {
        throw new Error('Failed to fetch recommendations')
      }
      const data = await res.json()
      setResults(data)
    } catch (err) {
      setError(err.message || 'Could not connect to backend')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <h1>SoR - Social Recommender</h1>
      <p className="subtitle">Find IT team members from the RDF knowledge graph</p>

      <section className="panel">
        <h2>Manual Search</h2>
        <form className="search-form" onSubmit={handleSearch}>
          <label>
            Skills (comma-separated)
            <input
              type="text"
              placeholder="e.g. Web technologies, Python"
              value={skillsInput}
              onChange={(e) => setSkillsInput(e.target.value)}
            />
          </label>

          {availableSkills.length > 0 && (
            <div className="skill-hints">
              <span>Available skills: </span>
              {availableSkills.map((skill) => (
                <button
                  key={skill.id}
                  type="button"
                  className="hint-btn"
                  onClick={() =>
                    setSkillsInput((prev) =>
                      prev ? `${prev}, ${skill.label}` : skill.label
                    )
                  }
                >
                  {skill.label}
                </button>
              ))}
            </div>
          )}

          <label>
            Countries (comma-separated)
            <input
              type="text"
              placeholder="e.g. Romania"
              value={countryInput}
              onChange={(e) => setCountryInput(e.target.value)}
            />
          </label>

          <label>
            Hobbies (comma-separated)
            <input
              type="text"
              placeholder="e.g. chess, classical music"
              value={hobbiesInput}
              onChange={(e) => setHobbiesInput(e.target.value)}
            />
          </label>

          <label>
            Aversions (comma-separated)
            <input
              type="text"
              placeholder="e.g. phone calls"
              value={aversionsInput}
              onChange={(e) => setAversionsInput(e.target.value)}
            />
          </label>

          <button type="submit" disabled={loading}>
            {loading ? 'Searching...' : 'Search'}
          </button>
        </form>
      </section>

      {error && <p className="error">{error}</p>}

      <section className="results">
        <h2>Search Results ({results.length})</h2>
        {results.length === 0 && !loading && (
          <p className="empty">No results yet. Try searching above.</p>
        )}
        <div className="cards">
          {results.map((person) => (
            <article
              key={person.id}
              className="card"
              vocab="https://schema.org/"
              prefix="foaf: http://xmlns.com/foaf/0.1/"
              resource={person.id}
              typeof="Person"
            >
              <div className="card-header">
                <h3 property="name">{person.name}</h3>
                <span className="score">Score: {person.score}</span>
              </div>
              <p>
                Country: <span property="addressCountry">{person.country}</span>
              </p>
              {person.matched_skills.length > 0 && (
                <p>
                  Skills:{' '}
                  {person.matched_skills.map((s) => (
                    <span key={s} className="tag" property="knowsAbout">
                      {s}
                    </span>
                  ))}
                </p>
              )}
              {person.matched_hobbies.length > 0 && (
                <p>
                  Hobbies:{' '}
                  {person.matched_hobbies.map((h) => (
                    <span key={h} className="tag" property="foaf:interest">
                      {h}
                    </span>
                  ))}
                </p>
              )}
              {person.conflicts.length > 0 && (
                <p className="conflict">
                  Conflicts: {person.conflicts.join(', ')}
                </p>
              )}
            </article>
          ))}
        </div>
      </section>
    </div>
  )
}

export default App
