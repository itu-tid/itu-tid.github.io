# Introduction to React

React is a JavaScript library for building interactive web applications. The idea underneath it is older than React and will outlive it: **the screen is a function of the data**.

In a spreadsheet, the content of a formula cell is a function of other data cells, and when those data cells change, the formula cell changes. In React, a component is a function of the data it depends on, and it is redrawn when that data changes. Spreadsheets are the original *reactive programming*. React is the most popular web version.

Another way to look at it is in terms of **imperative** vs **declarative** programming. You write functions that say what the page should look like for the data you have, and React draws it whenever you tell it the data has changed. The distinction between imperative and declarative programming is that in imperative programming you tell the computer what to do step by step and in declarative you tell it what you want to see and it decides how to get there.

This chapter builds the first version of the class app, a to-do list manager, out of such functions.

<div class="page-break"></div>
## Components

### A component is a function that returns a description of the screen

Here is a component that shows a to-do list with two items:

```jsx
export default function ToDoList() {
  return (
    <>
      <h1>To Do List for Anna</h1>
      <ul>
        <li>Buy milk</li>
        <li>Book the dentist</li>
      </ul>
    </>
  );
}
```

It is a plain JavaScript function. What it returns looks like HTML but is not the page itself; it is a *description* of what the page should contain, and React turns the description into the page.

> **In React:** a component's name starts with a capital letter. That is how React tells your components (`<ToDoList>`) apart from built-in tags (`<ul>`), so `toDoList` would not work.

### The markup is called JSX, and it is a little stricter than HTML

The HTML-like part is called **JSX** (JavaScript + XML). It looks like HTML but is a little stricter: a component returns a single element, which is why the examples wrap theirs in `<>…</>`, and every tag must be closed. The compiler names each rule the first time you break it, and [the appendix](#appendix-jsxs-rules) lists them.

### Curly braces put any JavaScript expression into the markup

Inside JSX, `{…}` opens a window back into JavaScript. Whatever expression is inside is evaluated and its value goes where the braces are, as text or as an attribute value. In the following example we define the name of the to-do list's owner in a separate variable that we pass to the JSX:

```jsx
const firstName = "Anna";
const h1Style = { backgroundColor: "palegreen" };

return (
  <>
    <h1 style={h1Style}>To Do List for {firstName}</h1>
    <ul>
      <li>Buy milk</li>
      <li>Book the dentist</li>
    </ul>
  </>
);
```

### "Double curlies" are an object written in place

You will often see `{{ … }}`. It is not new syntax: the outer pair is the window into JavaScript, the inner pair is an object defined inside it. The CSS style of a component can be defined in place as an object.

```jsx
<h1 style={{ backgroundColor: "palegreen" }}>...</h1>
```

## Props

### Props are a component's parameters

A component is a function, so it takes its data the way a function does: as parameters. In React they are called **props** (from *properties*).

When passing props to a component, you pass them like HTML attributes:

```jsx
function TwoListsApp() {
  return (
    <>
      <ToDoList firstName="Anna" todos={["Call Lea"]} />
      <ToDoList firstName="Lea" todos={["Buy milk"]} />
    </>
  );
}
```

and the component receives all of them as one object, called `props`:

```jsx
function ToDoList(props) {
  return (
    <>
      <h1>To Do List for {props.firstName}</h1>
      <ul>
        {/* ... props.todos ... */}
      </ul>
    </>
  );
}
```

### Destructuring makes components more readable

In JavaScript, destructuring extracts properties from an object by the name of their key.

Done in the function definition, it practically implements named parameters -- a way of passing parameters that is implemented in many languages:

```jsx
function ToDoList({ firstName, todos }) {
  return (
    <>
      <h1>To Do List for {firstName}</h1>
      <ul>
        {/* ... todos ... */}
      </ul>
    </>
  );
}
```

This has a benefit: the first line of the component says exactly what it needs, so you can understand it without reading its body. From here on, the components in these notes take their props this way.

<div class="page-break"></div>
## Lists

### A list on the screen is an array mapped to elements

```jsx
function ToDoList({ firstName, todos }) {
  return (
    <>
      <h1>To Do List for {firstName}</h1>
      <ul>
        {todos.map((text, index) => (
          <li key={index}>{text}</li>
        ))}
      </ul>
    </>
  );
}
```

Used with the two items from the beginning of the chapter:

```jsx
<ToDoList firstName="Anna" todos={["Buy milk", "Book the dentist"]} />
```

`map` turns an array of **strings** into an array of **elements**, and React draws an array of elements by drawing each one. That is the whole mechanism. Add a string to `todos` and a row appears; nothing else has to change.

### Markup is written inside the code, not in a separate template

Many web frameworks keep the markup in a separate template file with its own small language for loops and conditions. JSX puts it inside JavaScript instead, so the description of the screen can use everything the language has: variables, functions, `map`, `if`.

### A key tells React which item is which

When the data changes, React draws the list again and compares the new description with the old one, so that it changes only what differs. To compare, it has to know which new row corresponds to which old one, and the `key` is how it knows. A key must be unique among its siblings and must stay with its item: a database id is the usual choice. Leave it out and React warns you in the console.

The code above uses the array **index**, which is what everyone reaches for. While each row is nothing but text, it is fine. It stops being fine when a row holds something of its own: text typed into an input on that row, or which input has the cursor. Delete the first of three rows and the row that was index 1 becomes index 0, so React concludes that "the row with key 0 changed its text" rather than "the first row is gone", and whatever the old first row was holding stays behind on the row that took its place.

An index describes a *position*; a key should describe an *identity*. The to-do items get real ids of their own in the next chapter, when they can be added and removed.

<div class="page-break"></div>
## Children

### `children` carries markup the component only has to place

Props pass **data** into a component. `children` passes **markup**: everything written between the component's opening and closing tags.

Start without it. A panel that takes its content as an ordinary prop:

```jsx
function Panel({ title, text }) {
  return (
    <section className="panel">
      <h2>{title}</h2>
      <p>{text}</p>
    </section>
  );
}

<Panel title="Today" text="Nothing due." />
```

That works exactly as long as the content is one string. The moment you want a list inside the panel, or a button, you are stuck: a `<ul>` does not fit in a string. You would add an `items` prop, then `buttonLabel`, then `showIcon`, and the panel would slowly learn about everything that might ever go in it.

With `children`, the component stops describing its content and only describes its *frame*:

```jsx
function Panel({ title, children }) {
  return (
    <section className="panel">
      <h2>{title}</h2>
      {children}
    </section>
  );
}

<Panel title="Today">
  <ul>
    <li>Buy milk</li>
    <li>Call the landlord</li>
  </ul>
</Panel>

<Panel title="Nothing due">
  <p>Enjoy the afternoon.</p>
  <button>Add something anyway</button>
</Panel>
```

`Panel` does not know that there is a list, or a button. It knows it has a title and a frame to draw around whatever it is handed. That is why almost every layout component (cards, modals, page wrappers) ends up taking `children`.

> **The rule of thumb.** If it is data the component needs to *use* (a title, a count, a
> user), make it a prop. If it is markup the component only needs to *place*, use `children`.

## Events

**The app now.** An **Add** button that does nothing yet.

### A handler is a function you hand over, not one you call

Clicks, keystrokes and touches are events, and responding to them is most of what a user interface does. You respond by giving an element a function to call when the event happens, usually defined inside the component and named `handle…`:

```jsx
function ToDoList({ firstName, todos }) {
  function handleAdd() {
    console.log("we should add a new item");
  }

  return (
    <>
      <ul>...</ul>
      <button onClick={handleAdd}>Add New Task</button>
    </>
  );
}
```

The braces hold the function itself, not a call to it:

```jsx
<button onClick={handleAdd}>Add</button>   // hands React the function
<button onClick={handleAdd()}>Add</button> // calls it now, hands React the result
```

The second one runs `handleAdd` while the component is being drawn, before anybody has clicked, and gives `onClick` whatever it returned, usually `undefined`. If a handler fires once on load and never again, this is why.

### A handler receives an event object

The handler is called with an `event` argument describing what happened: which element was clicked, where the mouse was, which key was pressed. Often you can ignore it.

<!-- lecture 1 stopped here; state and bubbling opened lecture 2 -->

### Events bubble up from the element to its ancestors

An event on an element is also an event on everything that contains it. If a button and the row around it both have an `onClick`, a click on the button runs both, the inner one first.

You meet this as soon as each row gets a delete button:

```jsx
<li onClick={() => toggleDone(id)}>
  {text}
  <button onClick={() => remove(id)}>×</button>
</li>
```

Click the **×** and both handlers run: the item is deleted, and the row you just deleted is also toggled. Calling `event.stopPropagation()` in the button's handler stops the event there. Its sibling, `event.preventDefault()`, stops the browser's own reaction to an event, such as a form reloading the page when it is submitted; it comes back in the next chapter.

## The whole app

**The app now.** Two lists and a panel, put together on one page.

### The screen is a tree of components

A list row is a component. So is the list, and so is the whole page. You build a screen by nesting small components inside bigger ones, and there is no other unit: it is components all the way down.

Here is the page from the end of the first lecture. `App` is a component too, and all it does is put the others together:

```jsx
function App() {
  return (
    <>
      <ToDoList firstName="Anna" todos={["Call the landlord", "Book the dentist"]} />
      <ToDoList firstName="Konstantina" todos={["Buy milk", "Book the dentist"]} />

      <Panel title="Lea">
        <ol>
          <li>Prepare Figma Tutorial</li>
          <li>Prepare Assignment</li>
        </ol>
      </Panel>
    </>
  );
}
```

Drawn as a tree:

```
App
├── ToDoList  (Anna)
│   ├── h1
│   ├── ul → li, li
│   └── button
├── ToDoList  (Konstantina)
│   └── …
└── Panel  (Lea)
    ├── h2
    └── ol → li, li      ← its children, handed in by App
```

## Exam Questions

### 1. Why is the markup of a React component written inside the JavaScript rather than in a separate template?

### 2. Why does React need a `key` when it renders a list? When is the array index not good enough?

### 3. When would you pass content to a component as `children` rather than as a prop?

### 4. What is the difference between `onClick={handleAdd}` and `onClick={handleAdd()}`?

## References

From the [react.dev](https://react.dev) documentation:

- Describing the UI
	- [Your First Component](https://react.dev/learn/your-first-component)
	- [Writing Markup with JSX](https://react.dev/learn/writing-markup-with-jsx)
	- [JavaScript in JSX with Curly Braces](https://react.dev/learn/javascript-in-jsx-with-curly-braces)
	- [Passing Props to a Component](https://react.dev/learn/passing-props-to-a-component)
	- [Rendering Lists](https://react.dev/learn/rendering-lists), with good exercises at the bottom of the page

- Adding Interactivity
	- [Responding to Events](https://react.dev/learn/responding-to-events)

## Appendix: JSX's rules

### JSX is stricter than HTML

Because each tag becomes a function call, and a function returns one value, **a component returns a single element**:

```jsx
// does not compile: two elements side by side
return (
  <h1>My To-Do</h1>
  <ul>...</ul>
);

// one element: a fragment around both
return (
  <>
    <h1>My To-Do</h1>
    <ul>...</ul>
  </>
);
```

`<>…</>` is a **fragment**: it groups elements without adding anything to the page. A `<div>` would work too, but it puts a real, useless element in the output.

The other differences from HTML are small and the error messages name them. Every tag must be closed (`<img />`, `<br />`). Attributes are camelCase: `onclick` is `onClick`, and the CSS property `background-color` is `backgroundColor`. And `class`, a reserved word in JavaScript, is written `className`.
