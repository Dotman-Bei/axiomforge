// frontend/src/components/TechnicalSchematics.tsx
// Precision technical SVG schematics matching the Oxide obsidian-emerald telemetry language.

export function ContradictionSchematic() {
  return (
    <svg
      className="af-schematic-svg"
      viewBox="0 0 240 96"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <defs>
        <pattern id="af-hatch-rose" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="6" stroke="#D95B7A" strokeWidth="1.2" strokeOpacity="0.45" />
        </pattern>
      </defs>
      {/* Subtle coordinate grid */}
      <path d="M0 24H240M0 48H240M0 72H240M60 0V96M120 0V96M180 0V96" stroke="#1F2124" strokeWidth="0.75" />

      {/* Left domain circle R1 (APPROVE) */}
      <circle cx="88" cy="48" r="30" fill="#002923" fillOpacity="0.42" stroke="#00D892" strokeWidth="1.2" />
      {/* Right domain circle R2 (REJECT) */}
      <circle cx="132" cy="48" r="30" fill="#291219" fillOpacity="0.45" stroke="#D95B7A" strokeWidth="1.2" />

      {/* Overlapping collision lens */}
      <path
        d="M110 27.9A30 30 0 0 1 110 68.1A30 30 0 0 1 110 27.9Z"
        fill="url(#af-hatch-rose)"
        stroke="#D95B7A"
        strokeWidth="1.2"
      />
      <circle cx="110" cy="48" r="3.5" fill="#D95B7A" />
      <circle cx="110" cy="48" r="7" stroke="#D95B7A" strokeOpacity="0.55" strokeWidth="1" strokeDasharray="2 2" />

      {/* Counterexample callout vector */}
      <path d="M117 48H176L184 36H226" stroke="#D95B7A" strokeWidth="1" />
      <rect x="176" y="25" width="56" height="16" rx="2" fill="#291219" stroke="#632537" strokeWidth="1" />
      <text x="204" y="36" textAnchor="middle" fill="#D95B7A" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        UNSAT CORE
      </text>

      {/* Node labels */}
      <text x="64" y="51" fill="#00D892" fontSize="9" fontFamily="IBM Plex Mono, monospace">
        R1
      </text>
      <text x="142" y="51" fill="#D95B7A" fontSize="9" fontFamily="IBM Plex Mono, monospace">
        R2
      </text>
      <text x="8" y="14" fill="#6C6E70" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        TIER 50 · R1 ⊥ R2
      </text>
      <text x="176" y="86" fill="#9D9E9F" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        cex: margin=58.5
      </text>
    </svg>
  );
}

export function CoverageGapSchematic() {
  const cells = [
    [1, 1, 1, 1, 1, 1],
    [1, 1, 1, 0, 0, 1],
    [1, 1, 1, 0, 1, 1],
    [1, 1, 1, 1, 1, 1],
  ];
  return (
    <svg
      className="af-schematic-svg"
      viewBox="0 0 240 96"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <text x="8" y="13" fill="#6C6E70" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        DOMAIN PARTITION · ¬(R1 ∨ … ∨ Rn)
      </text>

      {cells.map((row, rIdx) =>
        row.map((covered, cIdx) => {
          const x = 14 + cIdx * 24;
          const y = 22 + rIdx * 16;
          return covered === 1 ? (
            <rect
              key={`${rIdx}-${cIdx}`}
              x={x}
              y={y}
              width="20"
              height="12"
              rx="1.5"
              fill="#002923"
              stroke="#057351"
              strokeWidth="0.9"
            />
          ) : (
            <g key={`${rIdx}-${cIdx}`}>
              <rect
                x={x}
                y={y}
                width="20"
                height="12"
                rx="1.5"
                fill="#241C0E"
                stroke="#E2A84B"
                strokeWidth="1"
                strokeDasharray="2.5 1.5"
              />
              <line x1={x + 4} y1={y + 6} x2={x + 16} y2={y + 6} stroke="#E2A84B" strokeWidth="0.8" />
            </g>
          );
        }),
      )}

      {/* Witness pointer */}
      <path d="M132 44H168" stroke="#E2A84B" strokeWidth="1" />
      <circle cx="122" cy="44" r="2.5" fill="#E2A84B" />
      <rect x="168" y="34" width="64" height="20" rx="2" fill="#241C0E" stroke="#59421B" strokeWidth="1" />
      <text x="200" y="47" textAnchor="middle" fill="#E2A84B" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        GAP WITNESS
      </text>
      <text x="168" y="69" fill="#9D9E9F" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        3 MAX BLOCKED
      </text>
      <text x="168" y="81" fill="#00D892" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        100% COVERED
      </text>
    </svg>
  );
}

export function ShadowedRuleSchematic() {
  return (
    <svg
      className="af-schematic-svg"
      viewBox="0 0 240 96"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <text x="8" y="13" fill="#6C6E70" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        PRIORITY STACK · MASKING TRACE
      </text>

      {/* P100 Guard */}
      <text x="8" y="33" fill="#9D9E9F" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        P100
      </text>
      <rect x="38" y="23" width="186" height="14" rx="1.5" fill="#002923" stroke="#00D892" strokeWidth="1" />
      <text x="46" y="33" fill="#00D892" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        R_INV · HARD INVARIANT FLOOR
      </text>

      {/* P80 Broad rule */}
      <text x="8" y="55" fill="#9D9E9F" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        P80
      </text>
      <rect x="38" y="45" width="154" height="14" rx="1.5" fill="#12161A" stroke="#057351" strokeWidth="1" />
      <text x="46" y="55" fill="#DEDEDE" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        R4 · SUPERSEDING GUARD
      </text>

      {/* Shadow cone from P80 down to P40 */}
      <path d="M54 59L54 67M160 59L160 67" stroke="#E2A84B" strokeWidth="1" strokeDasharray="2 2" />

      {/* P40 Shadowed/Dead rule */}
      <text x="8" y="78" fill="#6C6E70" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        P40
      </text>
      <rect
        x="54"
        y="67"
        width="106"
        height="14"
        rx="1.5"
        fill="#241C0E"
        stroke="#E2A84B"
        strokeWidth="1"
        strokeDasharray="3 2"
      />
      <text x="62" y="77" fill="#E2A84B" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        R11 · UNREACHABLE
      </text>

      <rect x="168" y="67" width="56" height="14" rx="1.5" fill="#291219" stroke="#632537" strokeWidth="0.9" />
      <text x="196" y="77" textAnchor="middle" fill="#D95B7A" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        PRUNE
      </text>
    </svg>
  );
}

export function SafetyInvariantSchematic() {
  return (
    <svg
      className="af-schematic-svg"
      viewBox="0 0 240 96"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <text x="8" y="13" fill="#6C6E70" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        EXACT DECIMAL · REALVAL BOUNDARY
      </text>

      {/* Forbidden zone (< 60.00%) */}
      <rect x="12" y="22" width="104" height="54" fill="#291219" fillOpacity="0.65" />
      {/* Safe zone (>= 60.00%) */}
      <rect x="116" y="22" width="112" height="54" fill="#002923" fillOpacity="0.45" />

      {/* Axes */}
      <line x1="12" y1="76" x2="228" y2="76" stroke="#2E3134" strokeWidth="1" />
      <line x1="12" y1="22" x2="12" y2="76" stroke="#2E3134" strokeWidth="1" />

      {/* Threshold vertical line at 60.00 */}
      <line x1="116" y1="20" x2="116" y2="80" stroke="#00D892" strokeWidth="1.5" strokeDasharray="3 2" />

      {/* Forbidden point 59.99 */}
      <circle cx="105" cy="49" r="3.5" fill="#D95B7A" />
      <line x1="101" y1="45" x2="109" y2="53" stroke="#06090B" strokeWidth="1.2" />
      <text x="20" y="38" fill="#D95B7A" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        FORBIDDEN
      </text>
      <text x="20" y="51" fill="#D95B7A" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        59.99% REJECT
      </text>

      {/* Safe point 60.00 */}
      <circle cx="127" cy="49" r="3.5" fill="#00D892" />
      <text x="138" y="38" fill="#00D892" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        CERTIFIED SAFE
      </text>
      <text x="138" y="51" fill="#DEDEDE" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        60.00% GUARD OK
      </text>

      <text x="116" y="90" textAnchor="middle" fill="#00D892" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        gross_margin_pct = 60.00
      </text>
    </svg>
  );
}

export function ProbabilisticDriftSchematic() {
  return (
    <svg
      className="af-compare-svg"
      viewBox="0 0 420 110"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <path
        d="M0 28H420M0 56H420M0 84H420M84 0V110M168 0V110M252 0V110M336 0V110"
        stroke="#1F2124"
        strokeWidth="0.75"
      />
      {/* Prompt node */}
      <rect x="16" y="41" width="84" height="28" rx="2" fill="#12161A" stroke="#2E3134" />
      <text x="58" y="58" textAnchor="middle" fill="#9D9E9F" fontSize="9.5" fontFamily="IBM Plex Mono, monospace">
        PROMPT TEXT
      </text>

      {/* Diverging uncertain paths */}
      <path d="M100 55C136 55 142 26 184 26H272" stroke="#6C6E70" strokeWidth="1.2" strokeDasharray="4 3" />
      <path d="M100 55H272" stroke="#E2A84B" strokeWidth="1.2" strokeDasharray="3 3" />
      <path d="M100 55C136 55 142 84 184 84H272" stroke="#D95B7A" strokeWidth="1.2" strokeDasharray="4 3" />

      {/* Stochastic sampling nodes */}
      <circle cx="184" cy="26" r="3" fill="#6C6E70" />
      <circle cx="184" cy="55" r="3" fill="#E2A84B" />
      <circle cx="184" cy="84" r="3" fill="#D95B7A" />

      <text x="194" y="22" fill="#6C6E70" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        run #1 · temp drift
      </text>
      <text x="194" y="51" fill="#E2A84B" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        run #2 · missed edge
      </text>
      <text x="194" y="80" fill="#D95B7A" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        run #3 · invariant breach
      </text>

      {/* Unverified output box */}
      <rect x="272" y="16" width="132" height="78" rx="2" fill="#06090B" stroke="#632537" strokeDasharray="3 2" />
      <text x="338" y="42" textAnchor="middle" fill="#D95B7A" fontSize="9.5" fontFamily="IBM Plex Mono, monospace">
        NON-DETERMINISTIC
      </text>
      <text x="338" y="60" textAnchor="middle" fill="#6C6E70" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        400–2000ms · NO PROOF
      </text>
      <text x="338" y="76" textAnchor="middle" fill="#6C6E70" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        0% DOMAIN COVERAGE
      </text>
    </svg>
  );
}

export function DeterministicLatticeSchematic() {
  return (
    <svg
      className="af-compare-svg"
      viewBox="0 0 420 110"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <path
        d="M0 28H420M0 56H420M0 84H420M84 0V110M168 0V110M252 0V110M336 0V110"
        stroke="#1F2124"
        strokeWidth="0.75"
      />
      {/* Top & bottom invariant guard rails */}
      <line x1="16" y1="20" x2="404" y2="20" stroke="#057351" strokeWidth="1" strokeDasharray="2 3" />
      <line x1="16" y1="90" x2="404" y2="90" stroke="#057351" strokeWidth="1" strokeDasharray="2 3" />

      {/* Stage 1: Policy IR */}
      <rect x="16" y="40" width="84" height="30" rx="2" fill="#12161A" stroke="#057351" />
      <text x="58" y="58" textAnchor="middle" fill="#DEDEDE" fontSize="9.5" fontFamily="IBM Plex Mono, monospace">
        TYPED IR
      </text>

      <path d="M100 55H132" stroke="#00D892" strokeWidth="1.4" />
      <polygon points="132,51 139,55 132,59" fill="#00D892" />

      {/* Stage 2: Z3 SMT Lattice */}
      <rect x="140" y="34" width="110" height="42" rx="2" fill="#002923" stroke="#00D892" strokeWidth="1.2" />
      <text x="195" y="52" textAnchor="middle" fill="#00D892" fontSize="9.5" fontFamily="IBM Plex Mono, monospace">
        Z3 SMT SOLVER
      </text>
      <text x="195" y="66" textAnchor="middle" fill="#9D9E9F" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        4 PROOFS · 0 DEFECTS
      </text>

      <path d="M250 55H282" stroke="#00D892" strokeWidth="1.4" />
      <polygon points="282,51 289,55 282,59" fill="#00D892" />

      {/* Stage 3: SHA-256 Witness */}
      <rect x="290" y="34" width="114" height="42" rx="2" fill="#06090B" stroke="#00D892" strokeWidth="1.2" />
      <text x="347" y="52" textAnchor="middle" fill="#00D892" fontSize="9.5" fontFamily="IBM Plex Mono, monospace">
        CERTIFIED_SAFE
      </text>
      <text x="347" y="66" textAnchor="middle" fill="#DEDEDE" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        &lt;10ms · SHA-256
      </text>
    </svg>
  );
}

export function SelfHealSchematic() {
  return (
    <svg
      className="af-bento-svg"
      viewBox="0 0 460 124"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <path d="M0 31H460M0 62H460M0 93H460M115 0V124M230 0V124M345 0V124" stroke="#1F2124" strokeWidth="0.7" />

      {/* Attempt 1 */}
      <rect x="16" y="20" width="124" height="34" rx="2" fill="#12161A" stroke="#2E3134" />
      <text x="26" y="34" fill="#9D9E9F" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        ATTEMPT #1
      </text>
      <text x="26" y="47" fill="#DEDEDE" fontSize="9.5" fontFamily="IBM Plex Mono, monospace">
        Formalizer AST
      </text>

      {/* Arrow to diagnostic */}
      <path d="M140 37H174" stroke="#D95B7A" strokeWidth="1.2" />
      <polygon points="174,33 181,37 174,41" fill="#D95B7A" />

      {/* Diagnostic fault */}
      <rect x="182" y="20" width="136" height="34" rx="2" fill="#291219" stroke="#632537" />
      <text x="192" y="34" fill="#D95B7A" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        COMPILER DIAGNOSTIC
      </text>
      <text x="192" y="47" fill="#DEDEDE" fontSize="9" fontFamily="IBM Plex Mono, monospace">
        E_UNKNOWN_FIELD
      </text>

      {/* Retry loop path down and left to Attempt 2 */}
      <path d="M250 54V72H78V76" stroke="#E2A84B" strokeWidth="1.2" strokeDasharray="3 2" />
      <polygon points="74,74 78,81 82,74" fill="#E2A84B" />
      <text x="164" y="68" textAnchor="middle" fill="#E2A84B" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        BOUNDED SELF-HEAL FEEDBACK
      </text>

      {/* Attempt 2 */}
      <rect x="16" y="82" width="124" height="30" rx="2" fill="#12161A" stroke="#057351" />
      <text x="26" y="100" fill="#DEDEDE" fontSize="9.5" fontFamily="IBM Plex Mono, monospace">
        ATTEMPT #2 · FIXED
      </text>

      <path d="M140 97H298" stroke="#00D892" strokeWidth="1.4" />
      <polygon points="298,93 305,97 298,101" fill="#00D892" />

      {/* Validated IR */}
      <rect x="306" y="80" width="138" height="34" rx="2" fill="#002923" stroke="#00D892" strokeWidth="1.2" />
      <text x="375" y="95" textAnchor="middle" fill="#00D892" fontSize="9" fontFamily="IBM Plex Mono, monospace">
        POLICY IR VALID
      </text>
      <text x="375" y="107" textAnchor="middle" fill="#9D9E9F" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        0 DIAGNOSTICS · Z3 READY
      </text>
    </svg>
  );
}

export function ProofTreeSchematic() {
  return (
    <svg
      className="af-bento-svg"
      viewBox="0 0 460 124"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      {/* Left request box */}
      <rect x="12" y="14" width="174" height="96" rx="2" fill="#06090B" stroke="#2E3134" />
      <text x="22" y="30" fill="#00D892" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        POST /api/v1/policies/:id/decide
      </text>
      <line x1="12" y1="38" x2="186" y2="38" stroke="#1F2124" />
      <text x="22" y="54" fill="#9D9E9F" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        arr_usd:          250000
      </text>
      <text x="22" y="68" fill="#9D9E9F" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        gross_margin_pct: 59.99
      </text>
      <text x="22" y="82" fill="#9D9E9F" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        discount_pct:     18.0
      </text>
      <rect x="22" y="90" width="118" height="14" rx="1.5" fill="#002923" stroke="#057351" />
      <text x="81" y="100" textAnchor="middle" fill="#00D892" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        ZERO-LLM · 2.1ms
      </text>

      {/* Connector to proof tree */}
      <path d="M186 62H214" stroke="#00D892" strokeWidth="1.2" />
      <polygon points="214,58 221,62 214,66" fill="#00D892" />

      {/* Right emerald-tinted SHA-256 proof tree */}
      <rect x="222" y="14" width="226" height="96" rx="2" fill="#002923" fillOpacity="0.48" stroke="#057351" />
      <text x="234" y="30" fill="#00D892" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        SHA-256 PROOF WITNESS TREE
      </text>

      {/* Leaf nodes */}
      <rect x="234" y="40" width="60" height="20" rx="1.5" fill="#06090B" stroke="#057351" />
      <text x="264" y="53" textAnchor="middle" fill="#DEDEDE" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        RULE R2
      </text>
      <rect x="304" y="40" width="62" height="20" rx="1.5" fill="#06090B" stroke="#057351" />
      <text x="335" y="53" textAnchor="middle" fill="#DEDEDE" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        CLAUSE C2
      </text>
      <rect x="376" y="40" width="60" height="20" rx="1.5" fill="#06090B" stroke="#057351" />
      <text x="406" y="53" textAnchor="middle" fill="#00D892" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        Z3 SAT
      </text>

      {/* Tree convergence lines */}
      <path d="M264 60V72H406V60M335 60V80" stroke="#00D892" strokeWidth="1" />

      {/* Root digest */}
      <rect x="234" y="80" width="202" height="22" rx="1.5" fill="#06090B" stroke="#00D892" />
      <text x="335" y="94" textAnchor="middle" fill="#00D892" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        proof_hash: 9f82c1e4…a71b
      </text>
    </svg>
  );
}

export function MediationDiffSchematic() {
  return (
    <svg
      className="af-bento-svg"
      viewBox="0 0 460 124"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      {/* Top status bar */}
      <rect x="14" y="12" width="112" height="22" rx="2" fill="#291219" stroke="#632537" />
      <text x="70" y="26" textAnchor="middle" fill="#D95B7A" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        v1 · 4 DEFECTS
      </text>

      <path d="M126 23H324" stroke="#2E3134" strokeWidth="1.2" />
      <polygon points="324,19 331,23 324,27" fill="#00D892" />
      <rect x="176" y="13" width="110" height="20" rx="2" fill="#12161A" stroke="#2E3134" />
      <text x="231" y="26" textAnchor="middle" fill="#DEDEDE" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        Z3-GATED MEDIATOR
      </text>

      <rect x="332" y="12" width="114" height="22" rx="2" fill="#002923" stroke="#00D892" />
      <text x="389" y="26" textAnchor="middle" fill="#00D892" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        v2 · 0 DEFECTS
      </text>

      {/* Redline diff rows */}
      <rect x="14" y="44" width="432" height="28" rx="2" fill="#06090B" stroke="#1F2124" />
      <rect x="22" y="50" width="66" height="16" rx="1.5" fill="#241C0E" stroke="#59421B" />
      <text x="55" y="61" textAnchor="middle" fill="#E2A84B" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        MODIFY C4
      </text>
      <text x="98" y="61" fill="#DEDEDE" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        elevate tier priority 50 -&gt; 80 · resolves CONTRA-1
      </text>

      <rect x="14" y="80" width="432" height="28" rx="2" fill="#06090B" stroke="#1F2124" />
      <rect x="22" y="86" width="66" height="16" rx="1.5" fill="#291219" stroke="#632537" />
      <text x="55" y="97" textAnchor="middle" fill="#D95B7A" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        PRUNE C11
      </text>
      <text x="98" y="97" fill="#00D892" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        dead clause removed · FormalProofCertificate minted
      </text>
    </svg>
  );
}

export function AblationBarsSchematic() {
  return (
    <svg
      className="af-bento-svg"
      viewBox="0 0 460 124"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <path d="M108 16V102M186 16V102M264 16V102M342 16V102M420 16V102" stroke="#1F2124" strokeWidth="0.75" />

      {/* Raw LLM bar */}
      <text x="14" y="39" fill="#9D9E9F" fontSize="9" fontFamily="IBM Plex Mono, monospace">
        RAW LLM
      </text>
      <rect x="108" y="25" width="312" height="20" rx="1.5" fill="#06090B" stroke="#1F2124" />
      <rect x="108" y="25" width="276" height="20" rx="1.5" fill="#241C0E" stroke="#E2A84B" strokeWidth="1" />
      {/* Tail latency whisker */}
      <line x1="384" y1="35" x2="410" y2="35" stroke="#D95B7A" strokeWidth="1.2" strokeDasharray="2 2" />
      <line x1="410" y1="30" x2="410" y2="40" stroke="#D95B7A" strokeWidth="1.2" />
      <text x="118" y="38" fill="#E2A84B" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        840ms AVG · PROBABILISTIC DRIFT
      </text>

      {/* Z3 Engine bar */}
      <text x="14" y="75" fill="#00D892" fontSize="9" fontFamily="IBM Plex Mono, monospace">
        Z3 ENGINE
      </text>
      <rect x="108" y="61" width="312" height="20" rx="1.5" fill="#06090B" stroke="#1F2124" />
      <rect x="108" y="61" width="16" height="20" rx="1.5" fill="#00D892" />
      <text x="134" y="74" fill="#00D892" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        2.3ms AVG · 100% INVARIANT PARITY
      </text>

      {/* Scale & speedup pill */}
      <text x="108" y="114" fill="#6C6E70" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        0ms
      </text>
      <text x="260" y="114" fill="#6C6E70" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        500ms
      </text>
      <text x="394" y="114" fill="#6C6E70" fontSize="8" fontFamily="IBM Plex Mono, monospace">
        1000ms
      </text>

      <rect x="338" y="88" width="106" height="18" rx="2" fill="#002923" stroke="#057351" />
      <text x="391" y="100" textAnchor="middle" fill="#00D892" fontSize="8.5" fontFamily="IBM Plex Mono, monospace">
        365x SPEEDUP
      </text>
    </svg>
  );
}
