# React Development Rules

## Code Style
- Use consistent indentation (2 spaces)
- Use semicolons at the end of statements
- Use single quotes for strings, except when escaping
- Name components in PascalCase
- Name hooks in camelCase starting with "use"
- Name files to match the component they export (PascalCase)

## Best Practices
- Always specify keys in array.map() iterations
- Destructure props when possible
- Use early returns to reduce nesting
- Handle edge cases and errors gracefully
- Write self-documenting code with clear variable names
- Keep functions focused on a single responsibility

## React-Specific Rules
- Never mutate state directly
- Use functional updates when new state depends on previous state
- Clean up subscriptions and timers in useEffect
- Use useCallback for functions passed as props to prevent unnecessary re-renders
- Wrap expensive computations in useMemo
- Use React Fragments <>...</> instead of unnecessary divs
- Avoid using index as key in lists when order can change

## Accessibility
- Use semantic HTML elements
- Ensure proper color contrast
- Provide alternative text for images
- Ensure keyboard navigability
- Use ARIA attributes when necessary
- Test with screen readers

## Performance
- Bundle-split with React.lazy and Suspense
- Virtualize long lists with libraries like react-window
- Debounce expensive operations
- Use useEffect cleanup to prevent memory leaks
- Consider server-side rendering for SEO and initial load performance
