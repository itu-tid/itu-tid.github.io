# The `useContext` hook

In React, data flows one way: down, through props. A component can only see what its parent hands it. Usually that is a strength, because you can always find where a value comes from by walking up the tree. But some values are needed everywhere: who is logged in, the language, the color theme. Passing those by hand through every layer gets tedious. A *context* lets a component deep in the tree read a value straight from a component far above it, without the layers in between carrying it.

## Prop drilling

### A shared list should say who added each to-do

Once a list is shared, two people add to-dos to it, and you want to see which ones are yours. Suppose we extend `todo-26` so that each to-do remembers its author, and `ToDoItem` shows "you" next to your own:

```jsx
// in ToDoItem
{elem.authorId === user.id ? <Author>you</Author> : <Author>{elem.authorName}</Author>}
```

(How the author gets saved is in the [appendix](#appendix-saving-the-author).) The line needs `user`, and `user` lives in a `useState` in `App`, three levels up.

### Props get the user there, through two components that never use it

The path from `App` to a to-do is `App → ListPage → ToDoList → ToDoItem`. With props only, every component on that path has to take `user` and pass it on:

![The chain App, ListPage, ToDoList, ToDoItem, with user passed down as a prop at each step. App owns user and ToDoItem reads user.id; ListPage and ToDoList, marked in red, never use user and only pass it on](../images/prop-drilling-user.svg)

```jsx
// App.jsx
<Route path="/lists/:listId" element={<ListPage user={user} />} />

// ListPage.jsx
export default function ListPage({ user }) {
  ...
  <ToDoList key={list.id} list={list} user={user} />
}

// ToDoList.jsx
export default function ToDoList({ list, user }) {
  ...
  <ToDoItem key={elem.id} elem={elem} user={user} onDelete={handleDelete} onChange={handleToggle} />
}

// ToDoItem.jsx
export default function ToDoItem({ elem, user, onDelete, onChange }) {
```

`ListPage` and `ToDoList` do nothing with `user` except hand it on. This is called *prop drilling*. With one value and three levels it is bearable. Add the language, the theme and a second deep component that needs the user, and every signature in the app fills up with props that are only passing through. Every one of them is a place to forget one.

## Context

### A context is a value that any component below its provider can read

A context has three parts: you create it once, a provider high in the tree puts a value in it, and any component below reads the value with `useContext`.

#### `createContext` makes the box, in a file of its own

```jsx
// src/UserContext.js
import { createContext } from "react";

export const UserContext = createContext(null);
```

The argument (`null`) is the default. A component gets it if it reads the context without any provider above it.

#### The provider puts the value in, once, in `App`

```jsx
// App.jsx
import { UserContext } from "./UserContext.js";

return (
  <UserContext value={user}>
    <GlobalStyle />
    <Page>
      <Routes>...</Routes>
    </Page>
  </UserContext>
);
```

Everything inside `<UserContext value={user}>`, however deep, can now read `user`. Older code, and most tutorials, write `<UserContext.Provider value={user}>`. It means the same thing; React 19 lets you drop the `.Provider`.

#### `useContext` takes it out, only where it is needed

```jsx
// ToDoItem.jsx
import { useContext } from "react";
import { UserContext } from "../../UserContext.js";

export default function ToDoItem({ elem, onDelete, onChange }) {
  const user = useContext(UserContext);
  ...
}
```

`ListPage` and `ToDoList` are back to how they were: they don't mention `user` at all.

### When the user changes, every component that reads the context draws again

The provider's value is `user`, the state in `App`. When somebody logs out, `setUser(null)` draws `App` again, the provider gets a new value, and React draws again every component that called `useContext(UserContext)`, wherever it sits.

This is the difference from calling `Parse.User.current()` inside `ToDoItem`. That call would also give you the user, but React does not know it happened. Logging in or out would change what it returns without drawing anything, the same trap as in [Protecting Routes](../Routing/Protecting-Routes.md). A context carries *React state*, so changing it draws the screen again.

## Dependency injection

### A context is dependency injection that React observes

![The same chain with a context. App owns user and provides it with <UserContext value={user}>; ListPage and ToDoList know nothing of user; an arrow goes straight from the provider to ToDoItem, which reads user with useContext(UserContext) and is drawn again when it changes](../images/context-user.svg)

On the board in class, `UserContext` got three labels: *singleton*, *dependency inversion*, and *global + React state*. Each is partly right, and the parts that are wrong are worth seeing:

- **It is global only within its subtree.** Only the components below the provider can read it. A second `<UserContext value={…}>` further down gives its own subtree a different value, so there can be two users in one app, one per subtree. A singleton has exactly one instance; a context has one per provider.
- **It is dependency injection.** `ToDoItem` does not go and get the user, the way `Parse.User.current()` would. It only says that it needs one, and whatever provider sits above it decides which. That is also what makes it easy to try out on its own: wrap it in `<UserContext value={fakeUser}>` and it works without a login.
- **It is an observer, and that part is React's.** The context holds no state of its own; the state is the `useState` in `App`, and the context is only the channel. What React adds is the subscription: every component that calls `useContext(UserContext)` is registered as a reader, and when the provider gets a new value, React draws each reader again. Without the `useState` behind it, a context would be a constant.

The channel also works upwards, if the provider sends the setter down with the value:

```jsx
// App.jsx
<UserContext value={{ user, setUser }}>

// LogoutButton.jsx, anywhere below
const { setUser } = useContext(UserContext);
...
<button onClick={async () => { await logOut(); setUser(null); }}>Log out</button>
```

The logout button changes the state in `App`, and every reader of the context draws again. It is the [callbacks-up](Extracting-Components-and-Where-the-State-Goes.md) idea without the drilling: `setUser` travels down through the context instead of through every component on the way.

So the precise name is long, but it says everything: a context is **state that is global within its subtree**. Every component in the subtree can read it and, if the provider hands down the setter, change it, and React draws the readers again when it does.

### A custom hook hides the context behind one name

Each reader has to import both `useContext` and `UserContext`. A [custom hook](Custom-Hooks.md) folds the two into one line, and it is the one place to fix if the context ever changes:

```jsx
// src/UserContext.js
import { createContext, useContext } from "react";

export const UserContext = createContext(null);

export function useCurrentUser() {
  return useContext(UserContext);
}
```

```jsx
// ToDoItem.jsx
const user = useCurrentUser();
```

Libraries you already use work this way. `useParams()` from React Router reads a context that `<BrowserRouter>` in `main.jsx` provides. That is how `ListPage` knows the `listId` without `App` passing it down.

## When to use it

### Use context for values the whole app needs, and props for everything else

Context fits a value that many components at different depths need and that rarely changes: the logged-in user, the language, the theme, the router. It does not fit `todos`, which belong to one `ToDoList`. Props are still the default, for three reasons:

- **A prop shows the dependency, a context hides it.** `ToDoItem({ elem, user })` tells you what the component needs. With `useCurrentUser()` inside, you only find out by reading the body.
- **A component that reads a context only works under its provider.** Reuse `ToDoItem` somewhere without `<UserContext>` above it and `user` is `null`, so `user.id` crashes.
- **Every reader draws again when the value changes.** For the user, who changes twice a session, that does not matter. A value that changes on every keystroke, put in a context near the top, draws again large parts of the app.

If only one or two levels sit between the owner and the reader, pass the prop.

### Context works around a limit of React: data only flows down

React's model is that the screen is a function of the state, the state lives in components, and data travels down through props. Context is an escape from the last part. It is one of several: [`useRef`](The-useRef-Hook.md) escapes "every change draws again", and [`useEffect`](The-useEffect-Hook.md) escapes "drawing does nothing else". Each one exists because something did not fit the model, and each one makes the code a bit harder to follow, so reach for it only when the plain way hurts.

## Exam Questions

### 1. What is prop drilling, and how does a context avoid it?

### 2. In `todo-26`, `ToDoItem` needs the logged-in user. Why is `useContext(UserContext)` better than calling `Parse.User.current()` inside `ToDoItem`?

### 3. Give one value that belongs in a context and one that should stay a prop, and explain why.

### 4. What does a component get from `useContext(UserContext)` if no `<UserContext>` provider is above it?

### 5. A context is sometimes called a global variable. In what two ways is that wrong, and how can a component deep in the tree change its value?

## References

- [Passing Data Deeply with Context](https://react.dev/learn/passing-data-deeply-with-context), react.dev
- [`useContext`](https://react.dev/reference/react/useContext), react.dev reference

## Appendix: saving the author

### The author is a pointer to the user, set when the to-do is created

The author is a pointer to the user, set when the to-do is created, and read back in `toTodo`:

```js
// services/todoService.js
export async function addTodo(list, text) {
  const item = new TodoItem();
  ...
  item.set("author", Parse.User.current());
  ...
}

function toTodo(item) {
  return {
    ...
    authorId: item.get("author")?.id,
    authorName: item.get("author")?.get("username"),
  };
}
```

`authorName` is only there if the query asks Parse to include the author's row (`.include("author")` in `loadTodos`) and the user's ACL lets others read it, as `signUp` in `authService.js` already allows.
