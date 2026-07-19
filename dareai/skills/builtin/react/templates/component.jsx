import React from 'react';
import PropTypes from 'prop-types';

const {{name}} = ({{
  {#if props}}
{{#each props}}
  {{name}},
{{/each}}
  {/if}
}) => {
  return (
    <div className="{{name}}">
      {/* Component content */}
    </div>
  );
};

{{name}}.propTypes = {
  {#if props}
{{#each props}}
  {{name}}: PropTypes.{{
    switch @type
      case "string":
        "string"
      case "number":
        "number"
      case "boolean":
        "bool"
      case "array":
        "array"
      case "object":
        "object"
      case "function":
        "func"
      default:
        "any"
    }}
  {>{{#unless @last}},{{/unless}}
{{/each}}
  {/if}
};

{{name}}.defaultProps = {
  {#if props}
{{#each props}}
  {{name}}: {{defaultValue}},
{{/each}}
  {/if}
};

export default {{name}};
