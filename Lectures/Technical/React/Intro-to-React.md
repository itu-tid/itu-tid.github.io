# Introduction to React

React is a JavaScript library for building interactive web applications. The idea underneath it is older than React and will outlive it: **the screen is a function of the data**.

In a spreadsheet, the content of a formula cell is a function of other data cells, and when those data cells change, the formula cell changes. In React, a component is a function of the data it depends on, and it is redrawn when that data changes (the next chapter shows the redrawing). Spreadsheets are the original *reactive programming*. React is the most popular web version.

Another way to look at it is in terms of **imperative** vs **declarative** programming. In imperative programming you tell the computer what to do step by step; in declarative programming you tell it what you want to see, and it decides how to get there. To show a list imperatively, you would find the `<ul>`, create an `<li>` for each item and append it; declaratively, you return the list you want, and React works out the steps.

This chapter builds the first version of the class app, a to-do list manager, out of components.

## Components

### A component is a function that returns a description of the screen

Here is a component that shows a to-do list with two items:

```jsx
function ToDoList() {
  return (
    <>
      <h1>To Do List for Ada</h1>
      <ul>
        <li>Buy milk</li>
        <li>Book the dentist</li>
      </ul>
    </>
  );
}
```

It is a plain JavaScript function. What it returns looks like HTML but is not the page itself; it is a *description* of what the page should contain, and React turns the description into the page. (Which component goes on the page first is set up once, in `main.jsx`: see the [React Starter Kit](React-Starter-Kit.md).)

> **In React:** a component's name starts with a capital letter. That is how React tells your components (`<ToDoList>`) apart from built-in tags (`<ul>`), so `toDoList` would not work.

### The markup is called JSX, and it is a little stricter than HTML

The HTML-like part is called **JSX** (JavaScript + XML). It looks like HTML but is a little stricter: a component returns a single element, which is why the examples wrap theirs in `<>…</>`, an empty wrapper called a *fragment*, and every tag must be closed. The error message names each rule the first time you break it, and [the appendix](#appendix-jsxs-rules) lists them.

### Curly braces put any JavaScript expression into the markup

Inside JSX, `{…}` opens a window back into JavaScript. Whatever expression is inside is evaluated and its value goes where the braces are, as text or as an attribute value. In the following example we define the name of the to-do list's owner in a separate variable that we pass to the JSX, and the heading's style in an object, with the CSS names in camelCase (`backgroundColor`):

```jsx
function ToDoList() {
  const firstName = "Ada";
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
}
```

### "Double curlies" are an object written in place

You will often see `{{ … }}`. It is not new syntax: the outer pair is the window into JavaScript, the inner pair is an object defined inside it. The CSS style of an element can be defined in place as an object.

```jsx
<h1 style={{ backgroundColor: "palegreen" }}>...</h1>
```

### Markup is written inside the code, not in a separate template

Many web frameworks keep the markup in a separate template file with its own small language for loops and conditions. JSX puts it inside JavaScript instead, so the description of the screen can use everything the language has: variables, functions, `map`, `? :`.

## Props

### Props are a component's parameters

A component is a function, so it takes its data the way a function does: as parameters. In React they are called **props** (from *properties*).

When passing props to a component, you pass them like HTML attributes:

```jsx
function TwoListsApp() {
  return (
    <>
      <ToDoList firstName="Ada" todos={["Call Armin"]} />
      <ToDoList firstName="Armin" todos={["Buy milk"]} />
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
        {/* props.todos, shown under Lists */}
      </ul>
    </>
  );
}
```

### Destructuring makes components more readable

In JavaScript, destructuring extracts properties from an object by the name of their key: `const { firstName } = props;` reads `props.firstName` into a variable called `firstName`.

Done in the function definition, it practically gives you named parameters, which many languages, such as Python, have built in:

```jsx
function ToDoList({ firstName, todos }) {
  return (
    <>
      <h1>To Do List for {firstName}</h1>
      <ul>
        {/* todos, shown under Lists */}
      </ul>
    </>
  );
}
```

This has a benefit: the first line of the component says exactly what it needs, so you can understand it without reading its body. From here on, the components in these notes take their props this way.

## Lists

### A list on the screen is an array mapped to elements

```jsx
function ToDoList({ firstName, todos }) {
  return (
    <>
      <h1>To Do List for {firstName}</h1>
      <ul>
        {todos.map((todo) => <li key={todo}>{todo}</li>)}
      </ul>
    </>
  );
}
```

Used with the two items from the beginning of the chapter:

```jsx
<ToDoList
  firstName="Ada"
  todos={["Buy milk", "Book the dentist"]} />
```

`map` turns an array of **strings** into an array of **elements**, and React draws an array of elements by drawing each one. That is the whole mechanism. Pass one more string in `todos` and there is one more row; nothing else has to change. The `key` on each `<li>` comes next.

### React expects every element of a list to have a unique key

Leave the key out and React warns you in the console. A key must be **unique** among its siblings. The code above uses the to-do's text as its key, which works as long as no two to-dos have the same text: add a second "Buy milk" and React warns about two children with the same key. Each to-do will get a real id of its own in the next chapter, when items can be added and removed.

## Children

### Props are straightforward for data: strings, arrays, objects

Say we want to draw a frame with a title around some content. A first try takes everything as ordinary props: the title and the content as strings, and the style as an object:

```jsx
function Card({ title, text, style }) {
  return (
    <section style={style}>
      <h2>{title}</h2>
      <p>{text}</p>
    </section>
  );
}

<Card
  title="Nothing shared"
  text="Nobody has shared a list with you yet."
  style={{ border: "1px solid gray", padding: "1em" }}
/>
```

That works exactly as long as the content is one sentence. The moment you want a whole `ToDoList` inside the card, it does not fit a `text` prop meant for a sentence.

### A component does not always know up front what it will contain

A `Card` should not know whether it holds a to-do list or a paragraph.

React has a prop for exactly this: `children` passes **JSX** to the component, everything written between the component's opening and closing tags. That is why almost every layout component (cards, modals, page wrappers) ends up taking `children`, a prop like any other. The style is now `Card`'s own, the same for every card:

```jsx
const cardStyle = {
  border: "1px solid gray",
  padding: "1em",
};

function Card({ title, children }) {
  return (
    <section style={cardStyle}>
      <h2>{title}</h2>
      {children}
    </section>
  );
}

<Card title="Shared with me">
  <ToDoList
    firstName="Armin"
    todos={["Buy milk", "Book the dentist"]}
  />
</Card>

<Card title="Nothing shared">
  <p>Nobody has shared a list with you yet.</p>
</Card>
```

### Making a component into a frame

With `children`, the component stops describing its content and only describes its *frame*. Think of a picture frame: whoever makes the frame decides its wood, its color and its size, but not which picture goes in it. That is decided later, by whoever hangs the picture.

`Card` is split the same way. The border, the padding and the title are `Card`'s own: they look the same wherever a card appears, and if you change them, every card changes. What goes inside belongs to the component that *uses* the card: the code above puts a to-do list in one card and a sentence in the other, and `Card`'s code did not change at all. You could put a component in it tomorrow that does not exist today.

> **The rule of thumb.** If it is data the component needs to *use* (a name, a count, a
> list of to-dos), make it a prop. If it is JSX the component only needs to *place*, use `children`.

## Events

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
// hands React the function
<button onClick={handleAdd}>Add</button>

// calls it now, and hands React the result
<button onClick={handleAdd()}>Add</button>
```

The second one runs `handleAdd` while the component is being drawn, before anybody has clicked, and gives `onClick` whatever it returned, usually `undefined`. If a handler fires once on load and never again, this is why.

### A handler receives an event object

The handler is called with an `event` argument describing what happened: which element was clicked, where the mouse was, which key was pressed. Often you can ignore it, simply by not declaring the parameter. `handleAdd` above does exactly that:

```jsx
// the event is passed, and ignored
function handleAdd() {
  console.log("we should add a new item");
}
```

When you need it, declare it:

```jsx
function handleAdd(event) {
  // event.target is the element that was clicked
  console.log("clicked on", event.target);
}
```

The next subsection shows one use of it: stopping an event on its way up.

<!-- lecture 1 stopped here; state and bubbling opened lecture 2 -->

### Events bubble up from the element to its ancestors

An event on an element is also an event on everything that contains it. If a button and the row around it both have an `onClick`, a click on the button runs both.

Say each row of the list opens the to-do when clicked, and has a **×** button to delete it. Neither does anything real yet; the handlers only log:

```jsx
function ToDoList({ firstName, todos }) {
  function handleOpen(todo) {
    console.log("open", todo);
  }

  function handleDelete(todo) {
    console.log("delete", todo);
  }

  return (
    <ul>
      {todos.map((todo) => (
        <li key={todo} onClick={() => handleOpen(todo)}>
          {todo}
          <button onClick={() => handleDelete(todo)}>
            ×
          </button>
        </li>
      ))}
    </ul>
  );
}
```

Each handler needs to know *which* to-do was clicked, so `onClick` gets a small arrow function that calls it with the to-do: still a function handed over, not a call. The arrow function is what receives the event; it passes the to-do on instead.

Click the **×** next to *Buy milk* and the console shows both:

```
delete Buy milk
open Buy milk
```

The click reached the button first, then bubbled up to the `<li>` around it. To stop it at the button, the delete handler takes the event object, which it ignored until now, and calls `stopPropagation()` on it:

```jsx
function handleDelete(event, todo) {
  // the click goes no further than the button
  event.stopPropagation();
  console.log("delete", todo);
}

<button onClick={(event) => handleDelete(event, todo)}>
  ×
</button>
```

Now the console shows only `delete Buy milk`.

Its sibling, `event.preventDefault()`, stops the browser's own reaction to an event, such as a form reloading the page when it is submitted; it comes back in the next chapter.

## The whole app

**The app now.** Ada's list, and Armin's list framed as shared, are on one page.

### The screen is a tree of components

A list row could be a component. So is the list, and so is the whole page. You build a screen by nesting small components inside bigger ones, and there is no other unit: it is components all the way down.

`App` is a component too, and all it does is put the others together:

```jsx
function App() {
  return (
    <>
      <ToDoList
        firstName="Ada"
        todos={["Call the landlord", "Book the dentist"]}
      />

      <Card title="Shared with me">
        <ToDoList
          firstName="Armin"
          todos={["Buy milk", "Book the dentist"]}
        />
      </Card>
    </>
  );
}
```

Drawn as a tree, with `ToDoList` as in Lists:

```
App
├── ToDoList  (Ada)
│   ├── h1
│   └── ul → li, li
└── Card  (Shared with me)
    ├── h2
    └── ToDoList  (Armin)   ← Card's children, from App
        ├── h1
        └── ul → li, li
```

## Exam Questions

1. What is a component, and how is a screen built out of components?
2. How are props like a function's parameters?
3. What does destructuring do, and why does it make a component easier to read?
4. When would you pass content to a component as `children` rather than as an ordinary prop?
5. How does a component respond to a click, and what does the handler receive?
6. What is the difference between `onClick={handleAdd}` and `onClick={handleAdd()}`?

## References

From the [react.dev](https://react.dev) documentation:
- [Your First Component](https://react.dev/learn/your-first-component)
- [Writing Markup with JSX](https://react.dev/learn/writing-markup-with-jsx)
- [JavaScript in JSX with Curly Braces](https://react.dev/learn/javascript-in-jsx-with-curly-braces)
- [Passing Props to a Component](https://react.dev/learn/passing-props-to-a-component)
- [Rendering Lists](https://react.dev/learn/rendering-lists)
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
