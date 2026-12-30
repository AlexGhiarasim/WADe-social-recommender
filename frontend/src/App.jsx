import { useEffect, useState } from 'react'
import { QRCodeSVG } from 'qrcode.react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'

function splitInput(value) {
  return value
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean)
}

function parseSkillTurtle(turtleText) {
  const descMatch = turtleText.match(/schema:description\s+"([^"]+)"/)
  const urlMatch = turtleText.match(/schema:url\s+<([^>]+)>/)
  const logoMatch = turtleText.match(/schema:logo\s+<([^>]+)>/)
  return {
    description: descMatch ? descMatch[1] : '',
    url: urlMatch ? urlMatch[1] : '',
    logo: logoMatch ? logoMatch[1] : '',
  }
}

function App() {
  const [skillsInput, setSkillsInput] = useState('')
  const [countryInput, setCountryInput] = useState('')
  const [hobbiesInput, setHobbiesInput] = useState('')
  const [aversionsInput, setAversionsInput] = useState('')
  const [availableSkills, setAvailableSkills] = useState([])

  const [githubUsername, setGithubUsername] = useState('')
  const [user, setUser] = useState(null)
  const [userHobbies, setUserHobbies] = useState('')
  const [userAversions, setUserAversions] = useState('')

  const [selectedSkill, setSelectedSkill] = useState(null)
  const [skillDetails, setSkillDetails] = useState(null)
  const [skillLoading, setSkillLoading] = useState(false)

  const [results, setResults] = useState([])
  const [mode, setMode] = useState('search')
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
    setMode('search')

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

  async function handleImportGithub(e) {
    e.preventDefault()
    if (!githubUsername.trim()) return
    setLoading(true)
    setError('')

    try {
      const res = await fetch(
        `${API_URL}/users/github/${encodeURIComponent(githubUsername.trim())}`,
        { method: 'POST' }
      )
      if (!res.ok) {
        const body = await res.json().catch(() => ({}))
        throw new Error(body.detail || 'Failed to import GitHub profile')
      }
      const data = await res.json()
      setUser(data)
      setUserHobbies(data.hobbies.join(', '))
      setUserAversions(data.aversions.join(', '))
    } catch (err) {
      setError(err.message || 'Could not import GitHub profile')
    } finally {
      setLoading(false)
    }
  }

  async function handleSavePreferences(e) {
    e.preventDefault()
    if (!user) return
    setLoading(true)
    setError('')

    try {
      const res = await fetch(`${API_URL}/users/${user.id}/preferences`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          hobbies: splitInput(userHobbies),
          aversions: splitInput(userAversions),
        }),
      })
      if (!res.ok) {
        throw new Error('Failed to save preferences')
      }
      const data = await res.json()
      setUser(data)
    } catch (err) {
      setError(err.message || 'Could not save preferences')
    } finally {
      setLoading(false)
    }
  }

  async function loadUserRecommendations(userId) {
    setLoading(true)
    setError('')
    setMode('personal')

    try {
      const res = await fetch(`${API_URL}/users/${userId}/recommendations`)
      if (!res.ok) {
        throw new Error('Failed to fetch personal recommendations')
      }
      const data = await res.json()
      setResults(data)
    } catch (err) {
      setError(err.message || 'Could not fetch personal recommendations')
    } finally {
      setLoading(false)
    }
  }

  async function handleFeedback(personUri, liked) {
    if (!user) return
    const personId = personUri.split('/').pop()
    setError('')

    try {
      const res = await fetch(
        `${API_URL}/users/${user.id}/feedback/${personId}`,
        {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ liked }),
        }
      )
      if (!res.ok) {
        throw new Error('Failed to save feedback')
      }
      const updatedUser = await res.json()
      setUser(updatedUser)
      if (mode === 'personal') {
        await loadUserRecommendations(updatedUser.id)
      }
    } catch (err) {
      setError(err.message || 'Could not save feedback')
    }
  }

  async function handleSelectSkill(skill) {
    setSelectedSkill(skill)
    setSkillDetails(null)
    setSkillLoading(true)

    try {
      const res = await fetch(`${API_URL}/skills/${skill.id}`)
      if (!res.ok) {
        throw new Error('Could not load skill details')
      }
      const text = await res.text()
      setSkillDetails(parseSkillTurtle(text))
    } catch {
      setSkillDetails({ description: 'Could not load Wikidata info.', url: '', logo: '' })
    } finally {
      setSkillLoading(false)
    }
  }

  const profileRdfUrl = user
    ? `${API_URL}/profiles/github/${user.id.replace('github-', '')}`
    : ''

  return (
    <div className="container">
      <h1>SoR - Social Recommender</h1>
      <p className="subtitle">Find IT team members from the RDF knowledge graph</p>

      <section className="panel">
        <h2>1. GitHub Profile & Preferences</h2>
        <form className="inline-form" onSubmit={handleImportGithub}>
          <input
            type="text"
            placeholder="GitHub username (e.g. octocat)"
            value={githubUsername}
            onChange={(e) => setGithubUsername(e.target.value)}
          />
          <button type="submit" disabled={loading}>
            Import GitHub
          </button>
        </form>

        {user && (
          <div className="user-box">
            <div className="user-header">
              <div>
                <p>
                  <strong>User:</strong> {user.name} (<code>{user.id}</code>)
                </p>
                <p>
                  <strong>Detected skills:</strong>{' '}
                  {user.skills.length > 0 ? user.skills.join(', ') : 'None'}
                </p>
                <p>
                  <a href={profileRdfUrl} target="_blank" rel="noreferrer">
                    View RDF Profile (Turtle)
                  </a>
                </p>
              </div>
              <div className="qr-box">
                <QRCodeSVG value={profileRdfUrl} size={96} />
                <span>Scan RDF Profile</span>
              </div>
            </div>

            <form className="prefs-form" onSubmit={handleSavePreferences}>
              <label>
                Your hobbies (comma-separated)
                <input
                  type="text"
                  placeholder="e.g. chess, hiking"
                  value={userHobbies}
                  onChange={(e) => setUserHobbies(e.target.value)}
                />
              </label>
              <label>
                Your aversions (comma-separated)
                <input
                  type="text"
                  placeholder="e.g. phone calls"
                  value={userAversions}
                  onChange={(e) => setUserAversions(e.target.value)}
                />
              </label>
              <div className="actions">
                <button type="submit" disabled={loading}>
                  Save Preferences
                </button>
                <button
                  type="button"
                  className="secondary-btn"
                  disabled={loading}
                  onClick={() => loadUserRecommendations(user.id)}
                >
                  Get My Recommendations
                </button>
              </div>
            </form>
          </div>
        )}
      </section>

      <section className="panel">
        <h2>2. Manual Search</h2>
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

      {availableSkills.length > 0 && (
        <section className="panel">
          <h2>3. Skill Info (Wikidata)</h2>
          <div className="skill-hints">
            {availableSkills.map((skill) => (
              <button
                key={skill.id}
                type="button"
                className={
                  selectedSkill?.id === skill.id ? 'hint-btn active' : 'hint-btn'
                }
                onClick={() => handleSelectSkill(skill)}
              >
                {skill.label}
              </button>
            ))}
          </div>

          {selectedSkill && (
            <div className="skill-details">
              {skillLoading && <p>Loading Wikidata details...</p>}
              {skillDetails && (
                <>
                  <div className="skill-details-header">
                    {skillDetails.logo && (
                      <img
                        src={skillDetails.logo}
                        alt={selectedSkill.label}
                        className="skill-logo"
                      />
                    )}
                    <div>
                      <h3>{selectedSkill.label}</h3>
                      {skillDetails.description && <p>{skillDetails.description}</p>}
                    </div>
                  </div>
                  <div className="skill-links">
                    {skillDetails.url && (
                      <a href={skillDetails.url} target="_blank" rel="noreferrer">
                        Official Website
                      </a>
                    )}
                    {selectedSkill.wikidata && (
                      <a
                        href={selectedSkill.wikidata}
                        target="_blank"
                        rel="noreferrer"
                      >
                        Wikidata Entity
                      </a>
                    )}
                    <a
                      href={`${API_URL}/skills/${selectedSkill.id}`}
                      target="_blank"
                      rel="noreferrer"
                    >
                      RDF (Turtle)
                    </a>
                  </div>
                </>
              )}
            </div>
          )}
        </section>
      )}

      {error && <p className="error">{error}</p>}

      <section className="results">
        <h2>
          {mode === 'personal' ? 'Personal Recommendations' : 'Search Results'} (
          {results.length})
        </h2>
        {results.length === 0 && !loading && (
          <p className="empty">
            No results yet. Try importing a profile or searching above.
          </p>
        )}

        <div className="cards">
          {results.map((person) => {
            const isLiked = user?.liked?.includes(person.id)
            return (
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
                  <span className="score">
                    Score: {person.score}
                    {person.learned !== 0 && ` (learned: ${person.learned})`}
                  </span>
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
                {user && (
                  <div className="feedback-actions">
                    <button
                      type="button"
                      className={isLiked ? 'like-btn active' : 'like-btn'}
                      onClick={() => handleFeedback(person.id, true)}
                    >
                      {isLiked ? 'Liked' : 'Like'}
                    </button>
                    <button
                      type="button"
                      className="reject-btn"
                      onClick={() => handleFeedback(person.id, false)}
                    >
                      Reject
                    </button>
                  </div>
                )}
              </article>
            )
          })}
        </div>
      </section>
    </div>
  )
}

export default App
