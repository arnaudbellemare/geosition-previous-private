(function (global) {
  function skillCopyTransitions(locked, blocked) {
    if (locked) {
      return [
        { step: 'skill', state: 'done', label: blocked ? 'Selected' : 'Copied' },
        { step: 'verify', state: 'current', label: 'Verify next' },
      ];
    }
    return [
      { step: 'skill', state: blocked ? 'current' : 'done', label: blocked ? 'Select bundle' : 'Copied' },
      { step: 'fix', state: 'current', label: 'Fix next' },
    ];
  }

  global.GEOSITION_DASHBOARD_LOOP = {
    skillCopyTransitions: skillCopyTransitions,
  };
})(window);
