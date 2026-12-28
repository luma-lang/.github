# Luma

Luma is a systems programming language with TypeScript-style syntax. You can run a single file as a script, compile a native program for Linux, macOS or Windows, or build firmware.

[Install Luma](https://luma.mindhas403.dev/learn/get-started/) · [Language tour](https://luma.mindhas403.dev/learn/tour/) · [Reference](https://luma.mindhas403.dev/learn/reference/)

Save this as `scores.lm` and run `luma scores.lm`.

```ts
const scores = [12, 8, 15, 4];
let total = 0;
for (const score of scores) {
    total += score;
}
println(total);
```

## Projects

- [luma](https://github.com/luma-lang/luma) contains the compiler, command-line tools and language server. Browse the [examples](https://github.com/luma-lang/luma/tree/main/examples) for scripts, servers and firmware.
- [library](https://github.com/luma-lang/library) contains packages you can install in a Luma project. Each package documents its supported platforms and dependencies.
- [luma-vscode](https://github.com/luma-lang/luma-vscode) adds highlighting, diagnostics, formatting and build commands to Visual Studio Code.
- [website](https://github.com/luma-lang/website) contains the [Luma website](https://luma.mindhas403.dev) and its guides. The compiler repository supplies the language reference.

If you find a bug, open an issue in the relevant repository with a small example, your operating system and the output of `luma -V`.
