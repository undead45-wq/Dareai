def {{name}}({{
  {#if params}}
{{#each params}}
  {{name}}: {{typeHint}}
{{#if @last}}{{else}}, {{/if}}
{{/each}}
  {/if}
}) -> {{returnType}}:
    """
    {{docstring}}
    
    Args:
    {#if params}
{{#each params}}
        {{name}} ({{typeHint}}): {{description}}
{{/each}}
    {/if}
    
    Returns:
        {{returnType}}: {{returnDescription}}
    """
    {#if body}
{{body}}
    {#else}
    pass
    {/if}
