*** Test Cases ***
Mixed Access
    Log    ${config.timeout}
    Log    ${config}[retries]
    Log    ${config.other}

Extended Only
    Log    ${dict.key}
    Log    ${dict['key']}

Item Only
    Log    ${list}[0]
    Log    ${list}[1]

Both Syntaxes In One Access
    Log    ${mapping.key}[item]
    Log    ${mapping.other}

Case Insensitive Names
    Log    ${Settings.name}
    Log    ${SETTINGS}[name]

Different Variables
    Log    ${first}[key]
    Log    ${second.key}

Nested Variables
    Log    ${outer_${inner}}

Several Variables In One Token
    Log    ${alpha.key} and ${beta}[key]
    Log    ${alpha}[key] and ${beta.other}

Assignment Target
    ${assigned.key}    Set Variable    value
    ${assigned}[key]    Set Variable    value

*** Keywords ***
Keyword Arguments
    [Arguments]    ${data.key}
    Log    ${data}[key]

Escaped Variables
    Log    \${escaped.key}
    Log    \${escaped}[key]

*** Variables ***
${section.key}    value
