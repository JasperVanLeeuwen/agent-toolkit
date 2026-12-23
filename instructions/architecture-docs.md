## Architecture documentation

- The architecture model lives in `docs/architecture/` as C4 diagrams in Mermaid: a system
  context and a container diagram always; component, deployment and dynamic diagrams only where
  they help a reader.
- **Keep the model in step with the code.** A change that adds, removes or renames a container,
  an external system, a component shown in a diagram, or a relationship between them updates the
  diagrams in the same change. A reviewer treats a stale diagram as a finding.
- Diagrams describe what exists. Planned structure belongs in the change's design document until
  it is built.
- If the `c4-architecture` skill is installed, use it to create and update the diagrams.
