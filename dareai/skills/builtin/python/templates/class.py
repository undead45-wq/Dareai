class {{name}}({#if baseClass}({{baseClass}}){{/if}}):
    """
    {{docstring}}
    
    Attributes:
    {#if attributes}
{{#each attributes}}
        {{name}} ({{type}}): {{description}}
{{/each}}
    {/if}
    """
    
    def __init__({#
    if params}}
{{#each params}}
        self.{{name}}: {{typeHint}} = {{defaultValue}}
{{#if @last}}{{else}}, {{/if}}
{{/each}}
    {/if}):
        """
        Initialize a new {{name}} instance.
        
        Args:
        {#if params}
{{#each params}}
            {{name}} ({{typeHint}}): {{description}}
{{/each}}
        {/if}
        """
    {#if params}
{{#each params}}
        self.{{name}} = {{name}}
{{/each}}
    {/if}
    
    {#if methods}
{{#each methods}}
    
    def {{name}}(self{#
    if methodParams}}
{{#each methodParams}}
        {{name}}: {{typeHint}}
{{#if @last}}{{else}}, {{/if}}
{{/each}}
    {/if}) -> {{returnType}}:
        """
        {{description}}
        
        Args:
        {#if methodParams}
{{#each methodParams}}
            {{name}} ({{typeHint}}): {{description}}
{{/each}}
        {/if}
        
        Returns:
            {{returnType}}: {{returnDescription}}
        """
        {#if methodBody}
{{methodBody}}
        {#else}
        pass
        {/if}
    {/methods}}
    {/if}
