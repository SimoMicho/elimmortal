/* Easy knobs. Change a value, save, reload. */
window.CONFIG = {
  // Lose a battle and you get this many extra chances for the whole run.
  extraChances: 1,
  // After the last chance is gone the game locks: 'session' = until the browser tab is closed,
  // 'forever' = on this browser for good, 'off' = never locks.
  lockout: 'session',
  // 0.7 = easy, 1 = normal, 1.3 = brutal
  difficulty: 1,
  musicVolume: 0.55,
  sfxVolume: 0.7,
  roundSeconds: 99
};
