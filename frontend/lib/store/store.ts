import { configureStore } from '@reduxjs/toolkit';
import { setupListeners } from '@reduxjs/toolkit/query';
import { emptySplitApi } from './services/emptyApi';

export const makeStore = () => {
  const store = configureStore({
    reducer: {
      // Add the RTK Query API reducer
      [emptySplitApi.reducerPath]: emptySplitApi.reducer,
    },
    // Add the RTK Query middleware
    middleware: (getDefaultMiddleware) =>
      getDefaultMiddleware().concat(emptySplitApi.middleware),
  });

  // Setup listeners for refetchOnFocus/refetchOnReconnect
  setupListeners(store.dispatch);

  return store;
};

// Infer the type of makeStore
export type AppStore = ReturnType<typeof makeStore>;
// Infer the `RootState` and `AppDispatch` types from the store itself
export type RootState = ReturnType<AppStore['getState']>;
export type AppDispatch = AppStore['dispatch'];
